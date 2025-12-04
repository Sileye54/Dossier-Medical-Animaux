import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Container, Row, Col, Card, Form, Button, Alert, Spinner } from "react-bootstrap";
import { Lock, ShieldCheck, CheckCircle2 } from "lucide-react";
import Header from "../components/Header";
import { useAuth } from "../context/AuthContext";

function ChangerMotDePasse() {
  const { authFetch, refreshProfile } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ old_password: "", new_password: "", confirm: "" });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((f) => ({ ...f, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setSuccess(false);
    if (!form.old_password || !form.new_password || !form.confirm) {
      setError("Tous les champs sont obligatoires.");
      return;
    }
    if (form.new_password !== form.confirm) {
      setError("La confirmation ne correspond pas au nouveau mot de passe.");
      return;
    }
    setLoading(true);
    try {
      const res = await authFetch("http://127.0.0.1:8000/api/auth/change-password/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ old_password: form.old_password, new_password: form.new_password }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Impossible de changer le mot de passe");
      setSuccess(true);
      await refreshProfile();
      setTimeout(() => navigate("/"), 800);
    } catch (err) {
      setError(String(err.message || err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Header />
      <Container className="py-4">
        <Row className="justify-content-center">
          <Col md={6}>
            <Card className="shadow border-0">
              <Card.Header className="bg-dark text-white d-flex align-items-center gap-2">
                <ShieldCheck size={18} />
                <strong>Changer mon mot de passe</strong>
              </Card.Header>
              <Card.Body>
                <p className="text-muted">Vous devez mettre à jour votre mot de passe temporaire pour continuer.</p>
                {error && (
                  <Alert variant="danger" onClose={() => setError(null)} dismissible>
                    {error}
                  </Alert>
                )}
                {success && (
                  <Alert variant="success" className="d-flex align-items-center gap-2">
                    <CheckCircle2 size={18} />
                    Mot de passe mis à jour, redirection...
                  </Alert>
                )}

                <Form onSubmit={handleSubmit}>
                  <Form.Group className="mb-3">
                    <Form.Label className="fw-bold d-flex align-items-center gap-2">
                      <Lock size={16} />
                      Ancien mot de passe
                    </Form.Label>
                    <Form.Control
                      type="password"
                      name="old_password"
                      value={form.old_password}
                      onChange={handleChange}
                      required
                    />
                  </Form.Group>

                  <Form.Group className="mb-3">
                    <Form.Label className="fw-bold d-flex align-items-center gap-2">
                      <Lock size={16} />
                      Nouveau mot de passe
                    </Form.Label>
                    <Form.Control
                      type="password"
                      name="new_password"
                      value={form.new_password}
                      onChange={handleChange}
                      required
                    />
                  </Form.Group>

                  <Form.Group className="mb-4">
                    <Form.Label className="fw-bold d-flex align-items-center gap-2">
                      <Lock size={16} />
                      Confirmation
                    </Form.Label>
                    <Form.Control
                      type="password"
                      name="confirm"
                      value={form.confirm}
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
                    Mettre à jour
                  </Button>
                </Form>
              </Card.Body>
            </Card>
          </Col>
        </Row>
      </Container>
    </>
  );
}

export default ChangerMotDePasse;
