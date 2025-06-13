/* ---------- existing helper ---------- */
export function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(';').shift();
}

/* ---------- NEW helper ---------- */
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
