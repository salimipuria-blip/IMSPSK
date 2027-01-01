import { useState, type FormEvent } from 'react';
import { Eye, EyeOff, LogIn } from 'lucide-react';
import { login, useStore } from '../core/store';
import { forgetInitialPasswords, peekInitialPasswords } from '../core/initial-passwords';
import { ROLES } from '../core/permissions';
import { toast } from '../components/ui';
import { LocalOnlyNotice } from '../components/LocalOnlyNotice';
import { LoginBackdrop } from '../components/LoginBackdrop';

/**
 * Username-first entry.
 *
 * The password used to identify the account, which meant one key-stretch per active account and
 * no way to throttle or count attempts per person. The account is now named up front; the error
 * for an unknown username is the same one a wrong password gets, and it costs the same work.
 */
export function Login({ onSuccess }: { onSuccess: (password: string, mustChange: boolean) => void }) {
  const { db } = useStore();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [show, setShow] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [issued, setIssued] = useState(peekInitialPasswords);

  const submit = (e: FormEvent) => {
    e.preventDefault();
    if (!username || !password || busy) return;
    setBusy(true);
    setError('');
    // Argon2id is asynchronous (WASM), so the button state paints on its own; no setTimeout needed.
    void login(username, password).then((res) => {
      setBusy(false);
      if (res.ok) {
        toast(`${ROLES[res.user.role].title} · ${res.user.name}`, 'info');
        onSuccess(password, res.mustChange);
      } else {
        setError(res.error);
        setPassword('');
      }
    });
  };

  return (
    <div className="login fabric">
      <LoginBackdrop />
      <main className="login-card">
        <div className="login-hero-name">{db.settings.storeName}</div>
        <div className="login-hero-en">{db.settings.storeNameEn}</div>
        <div className="login-rule" aria-hidden />
        <LocalOnlyNotice />
        {issued && (
          <section className="card card-pad" data-testid="initial-passwords" style={{ marginBottom: 12 }}>
            <strong>رمزهای ورود اول — همین حالا یادداشت کنید</strong>
            <p className="muted">این رمزها فقط همین یک بار نمایش داده می‌شوند و در ورود اول باید عوض شوند.</p>
            <table style={{ width: "100%", tableLayout: "fixed" }}>
              <tbody>
                {db.users.filter((u) => issued[u.id]).map((u) => (
                  <tr key={u.id}>
                    <td>{u.name} · {ROLES[u.role].title}</td>
                    <td dir="ltr" className="latin" data-initial-password={u.id}>{issued[u.id]}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <button type="button" className="btn btn-ghost" onClick={() => { forgetInitialPasswords(); setIssued(null); }}>
              یادداشت کردم، پنهان شود
            </button>
          </section>
        )}
        <form onSubmit={submit}>
          <h1 className="sr-only">ورود به سامانهٔ {db.settings.storeName}</h1>
          <input
            className="input login-username"
            type="text"
            value={username}
            onChange={(e) => {
              setUsername(e.target.value);
              setError('');
            }}
            placeholder="نام کاربری"
            aria-label="نام کاربری"
            autoComplete="username"
            dir="ltr"
            name="username"
            style={{ marginBottom: 10 }}
            autoFocus
          />
          <div style={{ position: 'relative' }}>
            <input
              className="input"
              type={show ? 'text' : 'password'}
              value={password}
              onChange={(e) => {
                setPassword(e.target.value);
                setError('');
              }}
              placeholder="رمز ورود"
              aria-label="رمز ورود"
              autoComplete="current-password"
              dir="ltr"
              name="password"
              aria-invalid={!!error}
            />
            <button
              type="button"
              className="btn btn-ghost btn-icon"
              onClick={() => setShow((s) => !s)}
              aria-label={show ? 'پنهان کردن رمز' : 'نمایش رمز'}
              style={{ position: 'absolute', insetInlineEnd: 6, top: 7, color: 'var(--navy)' }}
            >
              {show ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </div>
          {error && <div className="error-text" role="alert">{error}</div>}
          <button className="btn btn-primary" type="submit" disabled={!password || busy}>
            <LogIn size={18} /> {busy ? 'در حال بررسی…' : 'ورود'}
          </button>
        </form>
        <div className="login-foot">
          <span className="latin">FJCOD</span> · {db.license.licensee}
        </div>
      </main>
    </div>
  );
}
