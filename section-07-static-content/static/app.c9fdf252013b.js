document.getElementById("load").addEventListener("click", async () => {
  const output = document.getElementById("output");

  output.textContent = "Loading...";

  const response = await fetch("/api/products");
  const products = await response.json();

  output.textContent = JSON.stringify(products, null, 2);
});
