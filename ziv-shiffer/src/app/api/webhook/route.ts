import { NextRequest, NextResponse } from "next/server";
import { supabase } from "@/lib/supabase";
import { analyzeConversation, analyzeChurnDeepDive } from "@/lib/claude";
import { hashTranscript } from "@/lib/hash";

export async function POST(request: NextRequest) {
  // 1. Verify secret
  const secret = request.headers.get("x-webhook-secret");
  if (secret !== process.env.WEBHOOK_SECRET) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const body = (await request.json()) as {
    recordId?: string;
    clientName?: string;
    transcript?: string;
  };
  const { recordId, clientName, transcript } = body;

  if (!transcript || !clientName) {
    return NextResponse.json({ error: "Missing clientName or transcript" }, { status: 400 });
  }

  // 2. Check duplicate by transcript hash
  const hash = hashTranscript(transcript);
  const { data: dup } = await supabase
    .from("analyses")
    .select("id")
    .eq("transcript_hash", hash)
    .maybeSingle();

  if (dup) {
    return NextResponse.json({ status: "duplicate" });
  }

  // 3. Run analysis
  const analysis = await analyzeConversation(transcript);
  const churnRisk: string = analysis.churnRisk?.level ?? "נמוך";
  const churnAnnounced: boolean = analysis.churnRisk?.announced === true;

  // 4. Deep dive if needed
  let churnDeepDive = null;
  if (churnAnnounced || churnRisk === "גבוה") {
    churnDeepDive = await analyzeChurnDeepDive(transcript);
  }

  // 5. Check if client exists (case-insensitive)
  const { data: existing } = await supabase
    .from("analyses")
    .select("id, version")
    .ilike("client_name", clientName)
    .order("created_at", { ascending: false })
    .limit(1)
    .maybeSingle();

  if (existing) {
    // 6a. Update
    await supabase
      .from("analyses")
      .update({
        transcript_hash: hash,
        airtable_record_id: recordId ?? null,
        churn_risk: churnRisk,
        churn_announced: churnAnnounced,
        analysis,
        churn_deep_dive: churnDeepDive,
        version: (existing.version as number) + 1,
        updated_at: new Date().toISOString(),
      })
      .eq("id", existing.id);

    return NextResponse.json({ status: "updated" });
  }

  // 6b. Create
  await supabase.from("analyses").insert({
    client_name: clientName,
    airtable_record_id: recordId ?? null,
    transcript_hash: hash,
    churn_risk: churnRisk,
    churn_announced: churnAnnounced,
    analysis,
    churn_deep_dive: churnDeepDive,
  });

  return NextResponse.json({ status: "created" });
}
