/** Resuelve nombres solo cuando hay una coincidencia única; nunca inventa direcciones. */
export function resolveContact(query, contacts = []) {
  const q = String(query || "").trim().toLocaleLowerCase("es");
  if (!q) return { status: "not_found", matches: [] };
  const matches = contacts.filter(c => {
    const name = String(c.name || "").toLocaleLowerCase("es");
    const email = String(c.email || "").toLocaleLowerCase("es");
    return name === q || email === q;
  }).filter(c => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(c.email || ""));
  if (matches.length === 0) return { status: "not_found", matches: [] };
  if (matches.length > 1) return { status: "ambiguous", matches };
  return { status: "resolved", contact: { name: matches[0].name, email: matches[0].email } };
}
