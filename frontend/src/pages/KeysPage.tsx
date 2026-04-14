import { useState, useEffect } from "react";
import { Plus, Trash2, Loader2, Copy, Check, KeyRound } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import type { APIKey, APIKeyCreated } from "@/types";

function CopyButton({ text }: { text: string }) {
  const [copied, setCopied] = useState(false);
  function copy() {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }
  return (
    <button
      onClick={copy}
      className="text-muted-foreground hover:text-foreground transition-colors"
    >
      {copied ? (
        <Check className="h-4 w-4 text-green-500" />
      ) : (
        <Copy className="h-4 w-4" />
      )}
    </button>
  );
}

export default function KeysPage() {
  const [keys, setKeys] = useState<APIKey[]>([]);
  const [loading, setLoading] = useState(false);
  const [newName, setNewName] = useState("");
  const [creating, setCreating] = useState(false);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [createdKey, setCreatedKey] = useState<APIKeyCreated | null>(null);
  const [activeKey, setActiveKey] = useState(
    () => localStorage.getItem("api_key") ?? ""
  );

  async function load() {
    setLoading(true);
    try {
      const res = await api.keys.list();
      setKeys(res);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    if (!newName.trim()) return;
    setCreating(true);
    try {
      const created = await api.keys.create(newName);
      setCreatedKey(created);
      setNewName("");
      load();
    } finally {
      setCreating(false);
    }
  }

  async function handleDelete(id: string) {
    setDeletingId(id);
    try {
      await api.keys.delete(id);
      setKeys((prev) => prev.filter((k) => k.id !== id));
    } finally {
      setDeletingId(null);
    }
  }

  function activateKey(key: string) {
    localStorage.setItem("api_key", key);
    setActiveKey(key);
  }

  return (
    <div className="flex flex-col h-full">
      <div className="border-b px-8 py-5">
        <h1 className="text-lg font-semibold">API Keys</h1>
        <p className="text-sm text-muted-foreground">
          Manage access keys for the API
        </p>
      </div>

      <div className="flex-1 overflow-auto px-8 py-6 max-w-2xl space-y-6">
        <div className="space-y-2">
          <h2 className="text-sm font-medium">Active session key</h2>
          <div className="flex gap-2">
            <Input
              value={activeKey}
              onChange={(e) => setActiveKey(e.target.value)}
              placeholder="Paste your API key here"
              type="password"
              className="font-mono text-xs"
            />
            <Button
              onClick={() => activateKey(activeKey)}
              variant="secondary"
            >
              Save
            </Button>
          </div>
          <p className="text-xs text-muted-foreground">
            Stored in localStorage, used for all API requests from this browser.
          </p>
        </div>

        <div className="border-t pt-6 space-y-4">
          <h2 className="text-sm font-medium">Create key</h2>
          <form onSubmit={handleCreate} className="flex gap-2">
            <Input
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              placeholder="Key name (e.g. dev-local)"
              required
            />
            <Button type="submit" disabled={creating}>
              {creating ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Plus className="h-4 w-4" />
              )}
              Create
            </Button>
          </form>

          {createdKey && (
            <Card className="border-green-200 bg-green-50">
              <CardContent className="pt-4 space-y-2">
                <p className="text-sm font-medium text-green-800">
                  Key created — copy it now, it won't be shown again.
                </p>
                <div className="flex items-center gap-2 bg-white rounded border px-3 py-2">
                  <code className="text-xs font-mono flex-1 break-all">
                    {createdKey.key}
                  </code>
                  <CopyButton text={createdKey.key} />
                </div>
                <div className="flex gap-2">
                  <Button
                    size="sm"
                    variant="secondary"
                    onClick={() => {
                      activateKey(createdKey.key);
                      setCreatedKey(null);
                    }}
                  >
                    Use this key
                  </Button>
                  <Button
                    size="sm"
                    variant="ghost"
                    onClick={() => setCreatedKey(null)}
                  >
                    Dismiss
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}
        </div>

        <div className="border-t pt-6 space-y-3">
          <h2 className="text-sm font-medium">Existing keys</h2>
          {loading && (
            <div className="flex items-center gap-2 text-muted-foreground text-sm">
              <Loader2 className="h-4 w-4 animate-spin" />
              Loading...
            </div>
          )}
          {!loading && keys.length === 0 && (
            <div className="flex flex-col items-center justify-center h-24 text-muted-foreground space-y-1">
              <KeyRound className="h-6 w-6 opacity-30" />
              <p className="text-xs">No keys yet</p>
            </div>
          )}
          {keys.map((key) => (
            <div
              key={key.id}
              className="flex items-center justify-between gap-3 rounded-lg border px-4 py-3"
            >
              <div className="space-y-0.5 min-w-0">
                <div className="flex items-center gap-2">
                  <span className="text-sm font-medium">{key.name}</span>
                  {key.is_active ? (
                    <Badge variant="success" className="text-xs">Active</Badge>
                  ) : (
                    <Badge variant="secondary" className="text-xs">Inactive</Badge>
                  )}
                </div>
                <p className="text-xs text-muted-foreground">
                  {key.last_used_at
                    ? `Last used ${new Date(key.last_used_at).toLocaleDateString()}`
                    : "Never used"}
                </p>
              </div>
              <Button
                variant="ghost"
                size="icon"
                className="shrink-0 text-muted-foreground hover:text-destructive"
                onClick={() => handleDelete(key.id)}
                disabled={deletingId === key.id}
              >
                {deletingId === key.id ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Trash2 className="h-4 w-4" />
                )}
              </Button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
