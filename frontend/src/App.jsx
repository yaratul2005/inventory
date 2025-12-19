import React, { useEffect, useState } from "react";
import {
  login,
  setToken,
  getToken,
  getProducts,
  getInventory,
  getOrders,
  createOrder,
} from "./api.js";

function Login({ onLoggedIn }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await login(email, password);
      setToken(data.access_token);
      onLoggedIn();
    } catch (err) {
      setError("Login failed");
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <h2>Login</h2>
      <form onSubmit={handleSubmit} className="form">
        <label>
          Email
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </label>
        <label>
          Password
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </label>
        {error && <div className="error">{error}</div>}
        <button type="submit" disabled={loading}>
          {loading ? "Logging in..." : "Login"}
        </button>
      </form>
    </div>
  );
}

function Dashboard() {
  const [products, setProducts] = useState([]);
  const [inventory, setInventory] = useState([]);
  const [orders, setOrders] = useState([]);
  const [status, setStatus] = useState("");

  async function refreshAll() {
    setStatus("Loading data...");
    try {
      const [p, inv, ord] = await Promise.all([
        getProducts(),
        getInventory(),
        getOrders(),
      ]);
      setProducts(p);
      setInventory(inv);
      setOrders(ord);
      setStatus("Data loaded");
    } catch (err) {
      console.error(err);
      setStatus("Failed to load data");
    }
  }

  useEffect(() => {
    refreshAll();
  }, []);

  async function handleQuickOrder(productId) {
    setStatus("Creating order...");
    try {
      const payload = {
        reseller_id: 1,
        items: [
          {
            product_id: productId,
            quantity: 1,
            unit_price: 1.0,
          },
        ],
      };
      await createOrder(payload);
      await refreshAll();
      setStatus("Order created");
    } catch (err) {
      console.error(err);
      setStatus("Failed to create order");
    }
  }

  return (
    <div className="dashboard">
      <header className="header">
        <h1>Inventory & Reseller Dashboard</h1>
        <div className="status">{status}</div>
      </header>
      <div className="grid">
        <section className="card">
          <h2>Products</h2>
          <button onClick={refreshAll}>Refresh</button>
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>SKU</th>
                <th>Name</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {products.map((p) => (
                <tr key={p.id}>
                  <td>{p.id}</td>
                  <td>{p.sku}</td>
                  <td>{p.name}</td>
                  <td>
                    <button onClick={() => handleQuickOrder(p.id)}>
                      Quick Order
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
        <section className="card">
          <h2>Inventory</h2>
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Product</th>
                <th>Warehouse</th>
                <th>Available</th>
                <th>Reserved</th>
              </tr>
            </thead>
            <tbody>
              {inventory.map((i) => (
                <tr key={i.id}>
                  <td>{i.id}</td>
                  <td>{i.product_id}</td>
                  <td>{i.warehouse_id}</td>
                  <td>{i.quantity_available}</td>
                  <td>{i.quantity_reserved}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
        <section className="card">
          <h2>Orders</h2>
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Reseller</th>
                <th>Status</th>
                <th>Total</th>
              </tr>
            </thead>
            <tbody>
              {orders.map((o) => (
                <tr key={o.id}>
                  <td>{o.id}</td>
                  <td>{o.reseller_id}</td>
                  <td>{o.status}</td>
                  <td>{o.total}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      </div>
    </div>
  );
}

export default function App() {
  const [loggedIn, setLoggedIn] = useState(!!getToken());

  return (
    <div className="app">
      {loggedIn ? (
        <Dashboard />
      ) : (
        <Login
          onLoggedIn={() => {
            setLoggedIn(true);
          }}
        />
      )}
    </div>
  );
}


