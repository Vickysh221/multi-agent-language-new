import { useState } from "react";

type ChatRoundResponse = {
  user: string;
  daycapture: string;
  knowledge: string | null;
  daycapture_followup: string | null;
  reflection: {
    conversationAlive: boolean;
    languageGainOccurred: boolean;
  };
};

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

export default function App() {
  const [message, setMessage] = useState(
    "I went to a cafe after work and tried to speak English with the barista.",
  );
  const [result, setResult] = useState<ChatRoundResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function runRound() {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat/round`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ message }),
      });

      if (!response.ok) {
        throw new Error(`Request failed with status ${response.status}`);
      }

      const payload = (await response.json()) as ChatRoundResponse;
      setResult(payload);
    } catch (caughtError) {
      const nextError =
        caughtError instanceof Error ? caughtError.message : "Unknown error";
      setError(nextError);
      setResult(null);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-parchment bg-[radial-gradient(circle_at_top_left,_rgba(255,248,225,0.9),_transparent_32%),linear-gradient(180deg,_#efe3d1_0%,_#f6efe4_100%)] px-5 py-12 text-ink">
      <div className="mx-auto max-w-5xl">
        <header className="mb-10">
          <p className="mb-3 text-sm uppercase tracking-[0.25em] text-moss">
            Language CrewAI Prototype
          </p>
          <h1 className="max-w-3xl font-display text-5xl leading-none sm:text-7xl">
            Two agents, one lightweight language learning loop.
          </h1>
          <p className="mt-5 max-w-2xl text-base leading-7 text-moss">
            Daycapture handles the natural conversation. Knowledge adds brief,
            practical feedback. This first version stays intentionally small.
          </p>
        </header>

        <section className="grid gap-6 lg:grid-cols-[1.25fr_0.95fr]">
          <div className="rounded-[28px] border border-[#ddcfbb] bg-card p-6 shadow-soft">
            <label
              htmlFor="message"
              className="text-sm uppercase tracking-[0.18em] text-moss"
            >
              Learner Message
            </label>
            <textarea
              id="message"
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              className="mt-4 min-h-48 w-full rounded-2xl border border-[#ddcfbb] bg-white/70 p-4 font-body text-base outline-none transition focus:border-ember"
            />
            <div className="mt-4 flex items-center gap-4">
              <button
                type="button"
                onClick={runRound}
                disabled={loading}
                className="rounded-full bg-ember px-5 py-3 font-medium text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {loading ? "Running..." : "Run One Round"}
              </button>
              <span className="text-sm text-moss">
                API: <code>{API_BASE_URL}</code>
              </span>
            </div>
            {error ? (
              <p className="mt-4 rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
                {error}
              </p>
            ) : null}
          </div>

          <div className="grid gap-4">
            <ResultCard
              title="User"
              body={result?.user ?? "Your current input will appear here."}
            />
            <ResultCard
              title="Daycapture"
              body={
                result?.daycapture ??
                "Daycapture responds first and keeps the conversation alive."
              }
            />
            <ResultCard
              title="Knowledge"
              body={
                result?.knowledge ??
                "Knowledge stays silent unless there is one good language point."
              }
            />
            <ResultCard
              title="Daycapture Follow-up"
              body={
                result?.daycapture_followup ??
                "If Knowledge speaks, Daycapture can add one line to bring the flow back."
              }
            />
            <ResultCard
              title="Reflection"
              body={
                result
                  ? JSON.stringify(result.reflection, null, 2)
                  : '{\n  "conversationAlive": true,\n  "languageGainOccurred": false\n}'
              }
            />
          </div>
        </section>
      </div>
    </main>
  );
}

function ResultCard({ title, body }: { title: string; body: string }) {
  return (
    <article className="rounded-[24px] border border-[#ddcfbb] bg-card p-5 shadow-soft">
      <p className="text-xs uppercase tracking-[0.2em] text-moss">{title}</p>
      <p className="mt-3 whitespace-pre-wrap text-sm leading-7 text-ink">{body}</p>
    </article>
  );
}
