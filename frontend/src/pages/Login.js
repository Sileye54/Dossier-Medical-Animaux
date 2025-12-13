import React, { useEffect, useState } from "react";
import { Container, Row, Col, Card, Form, Button, Alert, Spinner } from "react-bootstrap";
import { useNavigate } from "react-router-dom";
import { Lock, UserRound } from "lucide-react";
import "bootstrap/dist/css/bootstrap.min.css";
import { useAuth } from "../context/AuthContext";

function Login() {
  const navigate = useNavigate();
  const { refreshProfile, isAuthenticated } = useAuth();
  const [form, setForm] = useState({ username: "", password: "" });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    if (isAuthenticated) {
      navigate("/");
    }
  }, [isAuthenticated, navigate]);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setSuccess(false);
    setLoading(true);
    try {
      const translateAuthError = (detail) => {
        const msg = (detail || "").toString();
        if (msg.includes("No active account found")) {
          return "Aucun compte actif trouvé pour ces identifiants.";
        }
        if (msg.toLowerCase().includes("invalid")) {
          return "Identifiants incorrects.";
        }
        return msg || "Identifiants incorrects.";
      };

      const res = await fetch("http://127.0.0.1:8000/api/auth/token/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: form.username, password: form.password })
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(translateAuthError(data.detail));
      }
      localStorage.setItem("access_token", data.access);
      localStorage.setItem("refresh_token", data.refresh);
      const profile = await refreshProfile();
      setSuccess(true);
      setTimeout(() => {
        if (profile?.mustChangePassword) {
          navigate("/changer-mot-de-passe");
        } else {
          navigate("/");
        }
      }, 400);
    } catch (err) {
      setError(String(err.message || err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <section className="accueil-hero" style={{ minHeight: "60vh", display: "flex", alignItems: "center" }}>
        <Container>
          <Row className="justify-content-center">
            <Col md={6} lg={5}>
              <Card className="shadow-lg border-0">
                <Card.Body className="p-4">
                  <div className="d-flex align-items-center gap-2 mb-3">
                    <div className="icon-circle bg-info-subtle">
                      <Lock size={20} color="#0f172a" />
                    </div>
                    <h4 className="mb-0">Connexion</h4>
                  </div>
                  <p className="text-muted mb-4">
                    Accédez au tableau de bord avec vos identifiants vétérinaire.
                  </p>

                  {error && <Alert variant="danger" onClose={() => setError(null)} dismissible>{error}</Alert>}
                  {success && <Alert variant="success">Connexion réussie, redirection...</Alert>}

                  <Form onSubmit={handleSubmit}>
                    <Form.Group className="mb-3">
                      <Form.Label className="fw-bold d-flex align-items-center gap-2">
                        <UserRound size={16} />
                        Identifiant
                      </Form.Label>
                      <Form.Control
                        type="text"
                        name="username"
                        placeholder="Entrez votre identifiant"
                        value={form.username}
                        onChange={handleChange}
                        required
                      />
                    </Form.Group>

                    <Form.Group className="mb-3">
                      <Form.Label className="fw-bold d-flex align-items-center gap-2">
                        <Lock size={16} />
                        Mot de passe
                      </Form.Label>
                      <Form.Control
                        type="password"
                        name="password"
                        placeholder="••••••••"
                        value={form.password}
                        onChange={handleChange}
                        required
                      />
                    </Form.Group>

                    <Button
                      type="submit"
                      variant="primary"
                    className="w-100 d-flex align-items-center justify-content-center gap-2"
                      disabled={loading}
                    >
                      {loading ? <Spinner animation="border" size="sm" /> : <Lock size={16} />}
                      Se connecter
                    </Button>
                  </Form>
                </Card.Body>
              </Card>
            </Col>
          </Row>
        </Container>
      </section>
    </>
  );
}

export default Login;
