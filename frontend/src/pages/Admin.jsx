import React, { useEffect, useState } from "react";
import { Lock, LogOut, Users, Check, X, Mail } from "lucide-react";
import { toast } from "sonner";
import { adminLogin, getToken, adminLogout, getRSVPs } from "../lib/api";

export default function Admin() {
  const [authed, setAuthed] = useState(!!getToken());
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [rsvps, setRsvps] = useState([]);

  const load = async () => {
    try {
      const data = await getRSVPs();
      setRsvps(data);
    } catch {
      setRsvps([]);
    }
  };

  useEffect(() => {
    if (authed) load();
  }, [authed]);

  const login = async (e) => {
    e.preventDefault();
    try {
      await adminLogin(username, password);
      setAuthed(true);
      toast.success("Welcome back!");
    } catch {
      toast.error("Invalid username or password.");
    }
  };

  const logout = () => {
    adminLogout();
    setAuthed(false);
  };

  const attending = rsvps.filter((r) => r.attending === "yes");
  const totalGuests = attending.reduce((s, r) => s + 1 + Number(r.guests || 0), 0);

  if (!authed) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#F4EFE6] px-6">
        <form onSubmit={login} className="w-full max-w-sm bg-[#F9F5EE] border border-[#211E1A]/10 p-10 rounded-sm shadow-xl">
          <div className="w-12 h-12 rounded-full bg-[#9E2B25] text-[#F4EFE6] flex items-center justify-center mx-auto">
            <Lock size={20} />
          </div>
          <h1 className="mt-6 text-center font-serif-display text-3xl text-[#211E1A]">Admin Login</h1>
          <p className="mt-2 text-center text-sm text-[#6b6157]">Sign in to view RSVP submissions</p>
          <input
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="Username"
            className="mt-8 w-full bg-transparent border-b border-[#211E1A]/25 py-2.5 focus:outline-none focus:border-[#9E2B25]"
          />
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Password"
            className="mt-6 w-full bg-transparent border-b border-[#211E1A]/25 py-2.5 focus:outline-none focus:border-[#9E2B25]"
          />
          <button className="mt-8 w-full bg-[#211E1A] text-[#F4EFE6] text-[12px] uppercase tracking-widest-2 py-3.5 rounded-sm hover:bg-[#9E2B25] transition-colors">
            Sign In
          </button>
          <p className="mt-4 text-center text-[11px] text-[#9c9488]">Demo: admin / lovewins</p>
        </form>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#F4EFE6]">
      <header className="border-b border-[#211E1A]/12 px-6 md:px-10 py-5 flex items-center justify-between">
        <h1 className="font-serif-display text-2xl text-[#211E1A]">RSVP Dashboard</h1>
        <button onClick={logout} className="inline-flex items-center gap-2 text-[12px] uppercase tracking-widest-2 text-[#211E1A] hover:text-[#9E2B25]">
          <LogOut size={15} /> Logout
        </button>
      </header>

      <div className="max-w-[1100px] mx-auto px-6 py-10">
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-5 mb-10">
          <Stat label="Total Responses" value={rsvps.length} icon={<Mail size={18} />} />
          <Stat label="Attending" value={attending.length} icon={<Check size={18} />} />
          <Stat label="Expected Guests" value={totalGuests || 0} icon={<Users size={18} />} />
        </div>

        <div className="bg-[#F9F5EE] border border-[#211E1A]/10 rounded-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-[#ECE3D4] text-[#211E1A]">
                <tr>
                  {["Name", "Email", "Attending", "Meal", "Guests", "Notes"].map((h) => (
                    <th key={h} className="px-4 py-3 text-[11px] uppercase tracking-widest-2 font-semibold">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rsvps.length === 0 ? (
                  <tr><td colSpan={6} className="px-4 py-10 text-center text-[#6b6157]">No RSVPs yet.</td></tr>
                ) : rsvps.map((r) => (
                  <tr key={r.id} className="border-t border-[#211E1A]/8 align-top">
                    <td className="px-4 py-3 text-[#211E1A] font-medium">{r.full_name}</td>
                    <td className="px-4 py-3 text-[#4a443d]">{r.email}</td>
                    <td className="px-4 py-3">
                      {r.attending === "yes" ? (
                        <span className="inline-flex items-center gap-1 text-[#2e7d32]"><Check size={14}/> Yes</span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-[#9E2B25]"><X size={14}/> No</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-[#4a443d]">{r.meal || "—"}</td>
                    <td className="px-4 py-3 text-[#4a443d]">{r.guests || "0"}</td>
                    <td className="px-4 py-3 text-[#4a443d] max-w-[220px]">{r.notes || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}

function Stat({ label, value, icon }) {
  return (
    <div className="bg-[#F9F5EE] border border-[#211E1A]/10 rounded-sm p-6">
      <div className="flex items-center gap-2 text-[#9E2B25]">{icon}
        <span className="text-[11px] uppercase tracking-widest-2 text-[#6b6157]">{label}</span>
      </div>
      <p className="mt-3 font-serif-display text-4xl text-[#211E1A]">{value}</p>
    </div>
  );
}
