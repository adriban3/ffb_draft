// src/App.tsx
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useState, useMemo } from "react";

type Player = Record<string, any>;

const API = "http://localhost:8000";

async function fetchPlayers(
  position?: string | undefined,
  team_id?: number | undefined,
  available: boolean | undefined = true
): Promise<Player[]> {
  let url = `${API}/players?`;

  if (position) url += `position=${position}&`;
  if (team_id) url += `team_id=${team_id}&`;
  if (available) url += `available=${available}`;

  const res = await fetch(url);
  return res.json();
}

async function draftPlayer(payload: { player_id: number; round: number; team_id: number; pick: number }) {
  const params = new URLSearchParams(payload as any);
  const res = await fetch(`${API}/draft_record?${params}`, { method: "POST" });
  return res.json();
}

export default function App() {
  const [search, setSearch] = useState("");
  const [position, setPosition] = useState("");
  const [contextMenu, setContextMenu] = useState<{ x: number; y: number; player: Player } | null>(null);
  const [drafted, setDrafted] = useState<Set<number>>(new Set());

  const queryClient = useQueryClient();
  const { data: players = [], isLoading } = useQuery({ queryKey: ["players"], queryFn: fetchPlayers });

  const draftMutation = useMutation({
    mutationFn: draftPlayer,
    onSuccess: (_data, variables) => {
      setDrafted(prev => new Set(prev).add(variables.player_id));
      setContextMenu(null);
    },
  });

  const filtered = useMemo(() => {
    return players.filter(p => {
      const matchesName = !search || p.name?.toLowerCase().includes(search.toLowerCase());
      const matchesPos = !position || p.position === position;
      return matchesName && matchesPos;
    });
  }, [players, search, position]);

  const positions = useMemo(
    () => [...new Set(players.map(p => p.position).filter(Boolean))],
    [players]
  );

  const cols = players[0] ? Object.keys(players[0]) : [];

  function handleDraft(player: Player) {
    // TODO: replace hardcoded round/team_id/pick with real draft state later
    draftMutation.mutate({ player_id: player.id, round: 1, team_id: 1, pick: 1 });
  }

  if (isLoading) return <p style={{ padding: "2rem" }}>Loading...</p>;

  return (
    <div style={{ padding: "2rem", fontFamily: "sans-serif" }} onClick={() => setContextMenu(null)}>
      <h1>Draft Board</h1>

      <div style={{ display: "flex", gap: "1rem", marginBottom: "1rem" }}>
        <input
          placeholder="Search by name..."
          value={search}
          onChange={e => setSearch(e.target.value)}
          style={{ padding: "6px 10px", flex: 1 }}
        />
        <select value={position} onChange={e => setPosition(e.target.value)} style={{ padding: "6px 10px" }}>
          <option value="">All positions</option>
          {positions.map(pos => <option key={pos} value={pos}>{pos}</option>)}
        </select>
      </div>

      <p style={{ color: "#666", fontSize: "0.9rem" }}>{filtered.length} players</p>

      <table style={{ borderCollapse: "collapse", width: "100%" }}>
        <thead>
          <tr>
            {cols.map(c => (
              <th key={c} style={{ textAlign: "left", borderBottom: "2px solid #333", padding: "6px 10px" }}>
                {c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {filtered.map(p => (
            <tr
              key={p.id}
              onContextMenu={e => {
                e.preventDefault();
                e.stopPropagation();
                setContextMenu({ x: e.clientX, y: e.clientY, player: p });
              }}
              style={{
                borderBottom: "1px solid #ddd",
                opacity: drafted.has(p.id) ? 0.35 : 1,
                textDecoration: drafted.has(p.id) ? "line-through" : "none",
              }}
            >
              {cols.map(c => (
                <td key={c} style={{ padding: "6px 10px" }}>{p[c]}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>

      {contextMenu && (
        <div
          onClick={e => e.stopPropagation()}
          style={{
            position: "fixed",
            top: contextMenu.y,
            left: contextMenu.x,
            background: "white",
            border: "1px solid #ccc",
            boxShadow: "0 2px 8px rgba(0,0,0,0.15)",
            borderRadius: 4,
            zIndex: 1000,
            minWidth: 160,
          }}
        >
          <div
            style={{ padding: "8px 14px", fontSize: "0.85rem", color: "#888", borderBottom: "1px solid #eee" }}
          >
            {contextMenu.player.name}
          </div>
          <div
            onClick={() => handleDraft(contextMenu.player)}
            style={{ padding: "8px 14px", cursor: "pointer" }}
            onMouseEnter={e => (e.currentTarget.style.background = "#f0f0f0")}
            onMouseLeave={e => (e.currentTarget.style.background = "white")}
          >
            Draft Player
          </div>
        </div>
      )}
    </div>
  );
}