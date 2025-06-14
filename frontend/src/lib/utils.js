/* ---------- Get Cookie ---------- */
export function getCookie(name) {
  if (typeof document === 'undefined') {
    return null;
  }

  const cookieString = document.cookie;

  if (!cookieString) {
    return null;
  }

  const cookies = cookieString.split(';');
  for (let cookie of cookies) {
    const trimmed = cookie.trim();
    if (trimmed.startsWith(name + '=')) {
      return decodeURIComponent(trimmed.substring(name.length + 1));
    }
  }
  return null;
}

/* ---------- Format Unit ---------- */
export function formatUnit(qty, label) {
  const n = Number(qty);

  // kilograms → g or rounded-kg
  if (label === 'kg') {
    if (n < 1) return `${Math.round(n * 1000)} g`;
    return `${Math.round(n)} kg`;
  }

  // pieces → whole number
  if (label === 'pc') {
    return `${Math.round(n)} pc`;
  }

  // fallback
  return `${n} ${label}`;
}
