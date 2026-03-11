import { NextRequest, NextResponse } from "next/server";
import { getServerSession } from "next-auth";
import { authOptions } from "@/lib/auth";
import { analyzeChurnPatterns } from "@/lib/claude";

export async function POST(request: NextRequest) {
  const session = await getServerSession(authOptions);
  if (!session) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });

  const body = (await request.json()) as { analyses?: unknown[] };
  const { analyses } = body;

  if (!analyses?.length) {
    return NextResponse.json({ error: "No analyses provided" }, { status: 400 });
  }

  const result = await analyzeChurnPatterns(analyses);
  return NextResponse.json(result);
}
