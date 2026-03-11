import md5 from "md5";

export function hashTranscript(transcript: string): string {
  return md5(transcript.trim());
}
