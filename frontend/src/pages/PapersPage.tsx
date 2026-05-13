import { useState, useEffect, useRef } from "react";
import {
  Upload,
  Trash2,
  Loader2,
  FileText,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  Clock,
  Zap,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { api } from "@/lib/api";
import type { Paper } from "@/types";

const statusConfig = {
  ready: {
    label: "Ready",
    icon: CheckCircle2,
    variant: "success" as const,
  },
  processing: {
    label: "Processing",
    icon: Zap,
    variant: "warning" as const,
  },
  pending: { label: "Pending", icon: Clock, variant: "secondary" as const },
  failed: {
    label: "Failed",
    icon: AlertCircle,
    variant: "destructive" as const,
  },
};

function StatusBadge({ status }: { status: Paper["status"] }) {
  const { label, icon: Icon, variant } = statusConfig[status];
  return (
    <Badge variant={variant} className="flex items-center gap-1">
      <Icon className="h-3 w-3" />
      {label}
    </Badge>
  );
}

function UploadDialog({
  onUploaded,
}: {
  onUploaded: () => void;
}) {
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const fd = new FormData(form);
    if (!fd.get("file")) return;
    for (const key of Array.from(fd.keys())) {
      if (key === "file") continue;
      const value = fd.get(key);
      if (typeof value === "string" && value === "") fd.delete(key);
    }
    setLoading(true);
    setError(null);
    try {
      await api.papers.upload(fd);
      setOpen(false);
      form.reset();
      onUploaded();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setLoading(false);
    }
  }

  if (!open) {
    return (
      <Button onClick={() => setOpen(true)}>
        <Upload className="h-4 w-4" />
        Upload Paper
      </Button>
    );
  }

  return (
    <Card className="w-full max-w-lg">
      <CardContent className="pt-6">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-1">
            <label className="text-sm font-medium">Title *</label>
            <Input name="title" required placeholder="Paper title" />
          </div>
          <div className="space-y-1">
            <label className="text-sm font-medium">Authors</label>
            <Input name="authors" placeholder="Author 1, Author 2" />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div className="space-y-1">
              <label className="text-sm font-medium">Year</label>
              <Input name="year" type="number" placeholder="2024" />
            </div>
            <div className="space-y-1">
              <label className="text-sm font-medium">DOI</label>
              <Input name="doi" placeholder="10.1000/xyz" />
            </div>
          </div>
          <div className="space-y-1">
            <label className="text-sm font-medium">PDF File *</label>
            <Input
              ref={fileRef}
              name="file"
              type="file"
              accept=".pdf"
              required
            />
          </div>
          {error && (
            <p className="text-sm text-destructive">{error}</p>
          )}
          <div className="flex gap-2 justify-end">
            <Button
              type="button"
              variant="outline"
              onClick={() => setOpen(false)}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={loading}>
              {loading && <Loader2 className="h-4 w-4 animate-spin" />}
              {loading ? "Uploading..." : "Upload"}
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}

export default function PapersPage() {
  const [papers, setPapers] = useState<Paper[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    try {
      const res = await api.papers.list(50, 0);
      setPapers(res.items);
      setTotal(res.total);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function handleDelete(id: string) {
    setDeletingId(id);
    try {
      await api.papers.delete(id);
      setPapers((prev) => prev.filter((p) => p.id !== id));
      setTotal((t) => t - 1);
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <div className="flex flex-col h-full">
      <div className="border-b px-8 py-5 flex items-center justify-between">
        <div>
          <h1 className="text-lg font-semibold">Papers</h1>
          <p className="text-sm text-muted-foreground">
            {total} paper{total !== 1 ? "s" : ""} in the knowledge base
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="icon" onClick={load}>
            <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
          </Button>
          <UploadDialog onUploaded={load} />
        </div>
      </div>

      <div className="flex-1 overflow-auto px-8 py-6">
        {papers.length === 0 && !loading ? (
          <div className="flex flex-col items-center justify-center h-64 text-muted-foreground space-y-2">
            <FileText className="h-10 w-10 opacity-30" />
            <p className="text-sm">No papers yet. Upload a PDF to get started.</p>
          </div>
        ) : (
          <div className="space-y-2">
            {papers.map((paper) => (
              <div
                key={paper.id}
                className="flex items-start justify-between gap-4 rounded-lg border p-4 hover:bg-secondary/20 transition-colors"
              >
                <div className="min-w-0 space-y-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="font-medium text-sm truncate">
                      {paper.title}
                    </span>
                    <StatusBadge status={paper.status} />
                  </div>
                  <div className="flex items-center gap-3 text-xs text-muted-foreground flex-wrap">
                    {paper.authors.length > 0 && (
                      <span>
                        {paper.authors.slice(0, 3).join(", ")}
                        {paper.authors.length > 3 && " et al."}
                      </span>
                    )}
                    {paper.year && <span>{paper.year}</span>}
                    {paper.journal && <span>{paper.journal}</span>}
                    {paper.chunk_count > 0 && (
                      <span>{paper.chunk_count} chunks</span>
                    )}
                  </div>
                  {paper.keywords.length > 0 && (
                    <div className="flex gap-1 flex-wrap">
                      {paper.keywords.slice(0, 5).map((kw) => (
                        <Badge
                          key={kw}
                          variant="secondary"
                          className="text-xs"
                        >
                          {kw}
                        </Badge>
                      ))}
                    </div>
                  )}
                </div>
                <Button
                  variant="ghost"
                  size="icon"
                  className="shrink-0 text-muted-foreground hover:text-destructive"
                  onClick={() => handleDelete(paper.id)}
                  disabled={deletingId === paper.id}
                >
                  {deletingId === paper.id ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Trash2 className="h-4 w-4" />
                  )}
                </Button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
