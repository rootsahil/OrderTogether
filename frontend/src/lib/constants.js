let baseURL;

if (import.meta.env.MODE === "production") {
  baseURL = "https://drp54-f80fd876ffe7.herokuapp.com/";
} else {
  baseURL = "http://localhost:8000/";
}

export { baseURL };