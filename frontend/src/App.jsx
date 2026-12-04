import { useEffect, useRef, useState } from "react";
import {
  askProductAssistant,
  fetchProducts,
  updateProductStock,
} from "./api.js";

export default function App() {
  const [products, setProducts] = useState([]);
  const [searchTerm, setSearchTerm] = useState("");
  const [errorMessage, setErrorMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [stockValues, setStockValues] = useState({});
  const [savingProductId, setSavingProductId] = useState(null);
  const [stockError, setStockError] = useState("");
  const [stockMessage, setStockMessage] = useState("");
  const [chatInput, setChatInput] = useState("");
  const [chatMessages, setChatMessages] = useState([
    {
      role: "assistant",
      text: "Hi! Ask me about products, categories, prices, or stock in the current catalogue.",
      sources: [],
    },
  ]);
  const [isAskingAssistant, setIsAskingAssistant] = useState(false);
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chatMessages, isAskingAssistant]);

  async function handleChatSubmit(event) {
    event.preventDefault();
    const question = chatInput.trim();
    if (!question || isAskingAssistant) {
      return;
    }

    setChatInput("");
    setChatMessages((messages) => [
      ...messages,
      { role: "user", text: question, sources: [] },
    ]);
    setIsAskingAssistant(true);
    try {
      const result = await askProductAssistant(question);
      setChatMessages((messages) => [
        ...messages,
        { role: "assistant", text: result.answer, sources: result.sources },
      ]);
    } catch (error) {
      setChatMessages((messages) => [
        ...messages,
        { role: "assistant", text: error.message, sources: [], isError: true },
      ]);
    } finally {
      setIsAskingAssistant(false);
    }
  }

  async function handleStockUpdate(event, product) {
    event.preventDefault();
    const rawQuantity =
      stockValues[product.id] ?? String(product.stock_quantity);
    const quantity = Number(rawQuantity);
    if (
      rawQuantity.trim() === "" ||
      !Number.isInteger(quantity) ||
      quantity < 0
    ) {
      setStockError(
        "Enter a whole-number stock quantity greater than or equal to zero",
      );
      setStockMessage("");
      return;
    }

    setSavingProductId(product.id);
    setStockError("");
    setStockMessage("");
    try {
      const updatedProduct = await updateProductStock(product.id, quantity);
      setProducts((currentProducts) =>
        currentProducts.map((item) =>
          item.id === updatedProduct.id ? updatedProduct : item,
        ),
      );
      setStockValues((currentValues) => ({
        ...currentValues,
        [product.id]: updatedProduct.stock_quantity,
      }));
      setStockMessage(`${updatedProduct.name} stock updated.`);
    } catch (error) {
      setStockError(error.message);
    } finally {
      setSavingProductId(null);
    }
  }

  useEffect(() => {
    let isMounted = true;

    async function loadProducts() {
      try {
        setIsLoading(true);
        const result = await fetchProducts(searchTerm);
        if (isMounted) {
          setProducts(result);
          setErrorMessage("");
        }
      } catch (error) {
        if (isMounted) {
          setErrorMessage(error.message);
        }
      } finally {
        if (isMounted) {
          setIsLoading(false);
        }
      }
    }

    loadProducts();
    return () => {
      isMounted = false;
    };
  }, [searchTerm]);

  return (
    <main style={{ fontFamily: "Arial, sans-serif", margin: "2rem auto", maxWidth: 900, padding: "0 1rem" }}>
      <h1>Reliance Digital – Store Operations</h1>
      <p>Product catalogue and inventory overview</p>

      <section
        aria-labelledby="assistant-heading"
        style={{ border: "1px solid #ddd", borderRadius: 12, margin: "1.5rem 0", overflow: "hidden" }}
      >
        <header style={{ background: "#f5f7fa", borderBottom: "1px solid #ddd", padding: "1rem" }}>
          <h2 id="assistant-heading" style={{ margin: 0 }}>Store knowledge assistant</h2>
          <p style={{ margin: "0.4rem 0 0" }}>Chat about products, categories, prices, and stock.</p>
        </header>
        <div
          aria-label="Chat messages"
          aria-live="polite"
          role="log"
          style={{ display: "flex", flexDirection: "column", gap: "0.75rem", maxHeight: 360, minHeight: 180, overflowY: "auto", padding: "1rem" }}
        >
          {chatMessages.map((message, index) => (
            <article
              key={`${message.role}-${index}`}
              style={{
                alignSelf: message.role === "user" ? "flex-end" : "flex-start",
                background: message.role === "user" ? "#e8f1ff" : "#f5f5f5",
                borderRadius: 10,
                maxWidth: "85%",
                padding: "0.75rem 1rem",
              }}
            >
              <strong>{message.role === "user" ? "You" : "Assistant"}</strong>
              <p
                role={message.isError ? "alert" : undefined}
                style={{ margin: "0.35rem 0 0" }}
              >
                {message.text}
              </p>
              {message.sources.length > 0 && (
                <ul aria-label="Sources" style={{ margin: "0.5rem 0 0", paddingLeft: "1.25rem" }}>
                  {message.sources.map((source) => (
                    <li key={source.id}>
                      {source.name} (product #{source.id}, {source.category})
                    </li>
                  ))}
                </ul>
              )}
            </article>
          ))}
          {isAskingAssistant && (
            <p role="status" style={{ margin: 0 }}>Assistant is thinking...</p>
          )}
          <div ref={chatEndRef} />
        </div>
        <form
          onSubmit={handleChatSubmit}
          style={{ borderTop: "1px solid #ddd", display: "flex", gap: "0.5rem", padding: "1rem" }}
        >
          <label htmlFor="chat-input" style={{ position: "absolute", left: "-10000px" }}>
            Message the store assistant
          </label>
            <input
              id="chat-input"
              maxLength={500}
              required
              value={chatInput}
              onChange={(event) => setChatInput(event.target.value)}
              placeholder="Ask a question about the catalogue..."
              style={{ flex: 1, minWidth: 0, padding: "0.7rem" }}
            />
            <button type="submit" disabled={isAskingAssistant || !chatInput.trim()}>
              Send
            </button>
        </form>
      </section>

      <label htmlFor="product-search">Search products</label>
      <input
        id="product-search"
        value={searchTerm}
        onChange={(event) => setSearchTerm(event.target.value)}
        placeholder="Search by product name"
        style={{ display: "block", margin: "0.5rem 0 1.5rem", padding: "0.6rem", width: "min(100%, 360px)" }}
      />

      {isLoading && <p>Loading products...</p>}
      {errorMessage && <p role="alert">{errorMessage}</p>}
      {stockError && <p role="alert">{stockError}</p>}
      {stockMessage && <p role="status">{stockMessage}</p>}

      {!isLoading && !errorMessage && (
        <table cellPadding="10" style={{ borderCollapse: "collapse", width: "100%" }}>
          <thead>
            <tr>
              <th align="left">Product</th>
              <th align="left">Category</th>
              <th align="right">Price (INR)</th>
              <th align="right">Available stock</th>
              <th align="left">Update stock</th>
            </tr>
          </thead>
          <tbody>
            {products.map((product) => (
              <tr key={product.id} style={{ borderTop: "1px solid #ddd" }}>
                <td>{product.name}</td>
                <td>{product.category}</td>
                <td align="right">{product.price.toLocaleString("en-IN")}</td>
                <td align="right">{product.stock_quantity}</td>
                <td>
                  <form onSubmit={(event) => handleStockUpdate(event, product)}>
                    <input
                      type="number"
                      min="0"
                      step="1"
                      required
                      aria-label={`Stock quantity for ${product.name}`}
                      value={stockValues[product.id] ?? product.stock_quantity}
                      onChange={(event) =>
                        setStockValues((currentValues) => ({
                          ...currentValues,
                          [product.id]: event.target.value,
                        }))
                      }
                    />
                    <button
                      type="submit"
                      disabled={savingProductId === product.id}
                    >
                      {savingProductId === product.id ? "Saving..." : "Save"}
                    </button>
                  </form>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {!isLoading && !errorMessage && products.length === 0 && <p>No products found.</p>}
    </main>
  );
}
