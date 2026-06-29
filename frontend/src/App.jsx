import { useEffect, useState } from "react";
import { ensureCsrf, auth, patients } from "./api";

const EMPTY_NEW = {
  legacy_id: "",
  lastname: "",
  firstname: "",
  dept: "",
  visitdate: "",
  balance: "",
};

export default function App() {
  const [user, setUser] = useState({ isAuthenticated: false });
  const [rows, setRows] = useState([]);
  const [includeDeleted, setIncludeDeleted] = useState(false);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  // Login form state
  const [creds, setCreds] = useState({ username: "", password: "" });
  // Create form state
  const [draft, setDraft] = useState(EMPTY_NEW);

  async function refresh() {
    setError(null);
    try {
      const data = await patients.list({ includeDeleted });
      setRows(data.results ?? data); // paginated -> .results
    } catch (e) {
      setError(e.message);
    }
  }

  // On load: prime CSRF cookie, learn who we are, fetch the list.
  useEffect(() => {
    (async () => {
      try {
        await ensureCsrf();
        setUser(await auth.me());
      } catch (e) {
        setError(e.message);
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  useEffect(() => {
    refresh();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [includeDeleted]);

  async function handleLogin(e) {
    e.preventDefault();
    setError(null);
    try {
      setUser(await auth.login(creds.username, creds.password));
      setCreds({ username: "", password: "" });
    } catch (e) {
      setError(e.message);
    }
  }

  async function handleLogout() {
    await auth.logout();
    setUser({ isAuthenticated: false });
  }

  async function handleCreate(e) {
    e.preventDefault();
    setError(null);
    try {
      // Trim empty optional fields so the API gets nulls, not "".
      const payload = {
        legacy_id: Number(draft.legacy_id),
        lastname: draft.lastname,
        firstname: draft.firstname,
        dept: draft.dept,
        visitdate: draft.visitdate || null,
        balance: draft.balance || null,
      };
      await patients.create(payload);
      setDraft(EMPTY_NEW);
      refresh();
    } catch (e) {
      setError(e.message);
    }
  }

  async function handleDelete(legacyId) {
    setError(null);
    try {
      await patients.remove(legacyId);
      refresh();
    } catch (e) {
      setError(e.message);
    }
  }

  if (loading) return <p>Loading…</p>;

  return (
    <div>
      <h1>Patients</h1>

      <div className="row" style={{ justifyContent: "space-between" }}>
        {user.isAuthenticated ? (
          <span>
            Signed in as <strong>{user.username}</strong>{" "}
            <button onClick={handleLogout}>Log out</button>
          </span>
        ) : (
          <form className="row" onSubmit={handleLogin}>
            <input
              placeholder="username"
              value={creds.username}
              onChange={(e) => setCreds({ ...creds, username: e.target.value })}
            />
            <input
              placeholder="password"
              type="password"
              value={creds.password}
              onChange={(e) => setCreds({ ...creds, password: e.target.value })}
            />
            <button type="submit">Log in</button>
          </form>
        )}

        <label>
          <input
            type="checkbox"
            checked={includeDeleted}
            onChange={(e) => setIncludeDeleted(e.target.checked)}
          />{" "}
          show deleted
        </label>
      </div>

      {error && <p className="error">{error}</p>}

      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Last</th>
            <th>First</th>
            <th>Dept</th>
            <th>Visit</th>
            <th>Balance</th>
            <th>Active</th>
            {user.isAuthenticated && <th></th>}
          </tr>
        </thead>
        <tbody>
          {rows.map((p) => (
            <tr key={p.legacy_id} className={p.was_deleted ? "deleted" : ""}>
              <td>{p.legacy_id}</td>
              <td>{p.lastname}</td>
              <td>{p.firstname}</td>
              <td>{p.dept}</td>
              <td>{p.visitdate ?? "—"}</td>
              <td>{p.balance ?? "—"}</td>
              <td>{p.active ? "yes" : "no"}</td>
              {user.isAuthenticated && (
                <td>
                  <button onClick={() => handleDelete(p.legacy_id)}>delete</button>
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>

      {user.isAuthenticated && (
        <>
          <h2>Add patient</h2>
          <form className="row" onSubmit={handleCreate}>
            <input
              required
              placeholder="legacy_id"
              value={draft.legacy_id}
              onChange={(e) => setDraft({ ...draft, legacy_id: e.target.value })}
            />
            <input
              placeholder="last"
              value={draft.lastname}
              onChange={(e) => setDraft({ ...draft, lastname: e.target.value })}
            />
            <input
              placeholder="first"
              value={draft.firstname}
              onChange={(e) => setDraft({ ...draft, firstname: e.target.value })}
            />
            <input
              placeholder="dept"
              value={draft.dept}
              onChange={(e) => setDraft({ ...draft, dept: e.target.value })}
            />
            <input
              placeholder="visit (YYYY-MM-DD)"
              value={draft.visitdate}
              onChange={(e) => setDraft({ ...draft, visitdate: e.target.value })}
            />
            <input
              placeholder="balance"
              value={draft.balance}
              onChange={(e) => setDraft({ ...draft, balance: e.target.value })}
            />
            <button type="submit">Create</button>
          </form>
          <p style={{ fontSize: "0.8rem", color: "#666" }}>
            Note: legacy_id is required because the migrated table has no
            auto-increment sequence yet.
          </p>
        </>
      )}
    </div>
  );
}
