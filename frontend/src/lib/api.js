// API helper backed by the FastAPI backend.
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const TOKEN_KEY = "admin_token";

export async function submitRSVP(payload) {
  const { data } = await axios.post(`${API}/rsvp`, payload);
  return data;
}

export async function getRSVPs() {
  const token = getToken();
  const { data } = await axios.get(`${API}/rsvp`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return data;
}

export async function getGuestbook() {
  const { data } = await axios.get(`${API}/guestbook`);
  return data;
}

export async function addGuestbookEntry(payload) {
  const { data } = await axios.post(`${API}/guestbook`, payload);
  return data;
}

export async function adminLogin(username, password) {
  const { data } = await axios.post(`${API}/admin/login`, { username, password });
  localStorage.setItem(TOKEN_KEY, data.token);
  return data;
}

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function adminLogout() {
  localStorage.removeItem(TOKEN_KEY);
}
