import { NextRequest, NextResponse } from "next/server";
import { getServerSession } from "next-auth";
import { authOptions } from "@/lib/auth";
import { supabase } from "@/lib/supabase";
import { analyzeConversation, analyzeChurnDeepDive } from "@/lib/claude";
import { hashTranscript } from "@/lib/hash";

async function requireSession() {
  const session = await getServerSession(authOptions);
  if (!session) return null;
  return session;
}

// GET — list all analyses
export async function GET() {
  const session = await requireSession();
  if (!session) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });

  const { data, error } = await supabase
    .from("analyses")
    .select("*")
    .order("updated_at", { ascending: false });

  if (error) return NextResponse.json({ error: error.message }, { status: 500 });
  return NextResponse.json(data);
}

// POST — manual analysis from dashboard
export async function POST(request: NextRequest) {
  const session = await requireSession();
  if (!session) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });

  const body = (await request.json()) as { clientName?: string; transcript?: string };
  const { clientName, transcript } = body;

  if (!clientName || !transcript) {
    return NextResponse.json({ error: "Missing clientName or transcript" }, { status: 400 });
  }

  // Duplicate check
  const hash = hashTranscript(transcript);
  const { data: dup } = await supabase
    .from("analyses")
    .select("id")
    .eq("transcript_hash", hash)
    .maybeSingle();

  if (dup) return NextResponse.json({ status: "duplicate" });

  // Run analysis
  const analysis = await analyzeConversation(transcript);
  const churnRisk: string = analysis.churnRisk?.level ?? "נמוך";
  const churnAnnounced: boolean = analysis.churnRisk?.announced === true;

  let churnDeepDive = null;
  if (churnAnnounced || churnRisk === "גבוה") {
    churnDeepDive = await analyzeChurnDeepDive(transcript);
  }

  // Check existing client
  const { data: existing } = await supabase
    .from("analyses")
    .select("id, version")
    .ilike("client_name", clientName)
    .order("updated_at", { ascending: false })
    .limit(1)
    .maybeSingle();

  if (existing) {
    const { data: updated } = await supabase
      .from("analyses")
      .update({
        transcript_hash: hash,
        churn_risk: churnRisk,
        churn_announced: churnAnnounced,
        analysis,
        churn_deep_dive: churnDeepDive,
        version: (existing.version as number) + 1,
        updated_at: new Date().toISOString(),
      })
      .eq("id", existing.id)
      .select()
      .single();

    return NextResponse.json({ ...updated, status: "updated" });
  }

  const { data: created } = await supabase
    .from("analyses")
    .insert({
      client_name: clientName,
      transcript_hash: hash,
      churn_risk: churnRisk,
      churn_announced: churnAnnounced,
      analysis,
      churn_deep_dive: churnDeepDive,
    })
    .select()
    .single();

  return NextResponse.json({ ...created, status: "created" });
}

// DELETE — remove analysis by id
export async function DELETE(request: NextRequest) {
  const session = await requireSession();
  if (!session) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });

  const id = new URL(request.url).searchParams.get("id");
  if (!id) return NextResponse.json({ error: "Missing id" }, { status: 400 });

  const { error } = await supabase.from("analyses").delete().eq("id", id);
  if (error) return NextResponse.json({ error: error.message }, { status: 500 });

  return NextResponse.json({ status: "deleted" });
}
