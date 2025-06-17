let baseURL;

if (import.meta.env.MODE === "production") {
  console.log("Production")
  // baseURL = "https://drp54-f80fd876ffe7.herokuapp.com";
  baseURL = "https://drp54-backend.vercel.app";
} else {
  console.log("Local")
  baseURL = "http://localhost:8000";
}
console.log("BASE URL:", baseURL)

export { baseURL };