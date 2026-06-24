/* ═══ Auth API ═══════════════════════════════════════════════════ */
import { api } from './client';

export async function registerUser(data) {
  return await api.post('/register', {
    name: data.name,
    email: data.email,
    password: data.password,
    batch: data.batch
  });
}
