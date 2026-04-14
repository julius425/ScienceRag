import { useState } from "react";
import { Send, Loader2, BookOpen, ChevronDown, ChevronUp } from "lucide-react";
import ReactMarkdown from "react-markdown";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { api } from "@/lib/api";
import type { RAGResponse, SourceChunk } from "@/types";

function SourceCard({ source, index }: { source: SourceChunk; index: number }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="rounded-lg border p-3 text-sm space-y-1">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2 min-w-0">
          <span className="shrink-0 flex items-center justify-center w-5 h-5 rounded-full bg-secondary text-xs font-medium">
            {index + 1}
          </span>
          <span className="font-medium truncate">{source.paper_title}</span>
        </div>
        <div className="flex items-center gap-2 shrink-0">
          {source.page_number && (
            <span className="text-xs text-muted-foreground">
              p.{source.page_number}
            </span>
          )}
          <Badge variant="outline" className="text-xs">
            {(source.score * 100).toFixed(0)}%
          </Badge>
          <button
            onClick={() => setOpen((v) => !v)}
            className="text-muted-foreground hover:text-foreground transition-colors"
          >
            {open ? (
              <ChevronUp className="h-4 w-4" />
            ) : (
              <ChevronDown className="h-4 w-4" />
            )}
          </button>
        </div>
      </div>
      {open && (
        <p className="text-muted-foreground text-xs leading-relaxed pt-1 border-t">
          {source.text}
        </p>
      )}
    </div>
  );
}

export default function QueryPage() {
  const [question, setQuestion] = useState("");
  const [topK, setTopK] = useState(5);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<RAGResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!question.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const res = await api.rag.query({
        question,
        top_k: topK,
        score_threshold: 0.3,
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col h-full">
      <div className="border-b px-8 py-5">
        <h1 className="text-lg font-semibold">Query</h1>
        <p className="text-sm text-muted-foreground">
          Ask questions about ingested scientific papers
        </p>
      </div>

      <div className="flex-1 overflow-auto px-8 py-6 space-y-6 max-w-4xl w-full mx-auto">
        <form onSubmit={handleSubmit} className="space-y-3">
          <Textarea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="e.g. What CNN architectures are used for Raman spectra classification?"
            className="min-h-[100px] resize-none"
            onKeyDown={(e) => {
              if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
                handleSubmit(e);
              }
            }}
          />
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3 text-sm text-muted-foreground">
              <label className="flex items-center gap-2">
                Top-K results:
                <select
                  value={topK}
                  onChange={(e) => setTopK(Number(e.target.value))}
                  className="border rounded px-2 py-1 text-sm bg-background"
                >
                  {[3, 5, 8, 10].map((v) => (
                    <option key={v} value={v}>
                      {v}
                    </option>
                  ))}
                </select>
              </label>
              <span className="text-xs">⌘+Enter to send</span>
            </div>
            <Button type="submit" disabled={loading || !question.trim()}>
              {loading ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Send className="h-4 w-4" />
              )}
              {loading ? "Querying..." : "Send"}
            </Button>
          </div>
        </form>

        {error && (
          <div className="rounded-lg border border-destructive/50 bg-destructive/10 p-4 text-sm text-destructive">
            {error}
          </div>
        )}

        {result && (
          <div className="space-y-6">
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-base">Answer</CardTitle>
                <div className="flex gap-2 text-xs text-muted-foreground">
                  <span>{result.model}</span>
                  <span>·</span>
                  <span>{result.prompt_tokens + result.completion_tokens} tokens</span>
                </div>
              </CardHeader>
              <CardContent>
                <div className="prose prose-sm max-w-none dark:prose-invert">
                  <ReactMarkdown>{result.answer}</ReactMarkdown>
                </div>
              </CardContent>
            </Card>

            {result.sources.length > 0 && (
              <div className="space-y-3">
                <div className="flex items-center gap-2 text-sm font-medium">
                  <BookOpen className="h-4 w-4" />
                  Sources ({result.sources.length})
                </div>
                <Separator />
                <div className="space-y-2">
                  {result.sources.map((source, i) => (
                    <SourceCard key={i} source={source} index={i} />
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
