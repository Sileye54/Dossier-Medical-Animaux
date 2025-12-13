import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Container, Row, Col, Card, Button, Form, Alert, Spinner } from "react-bootstrap";
import { ChevronLeft, Save, CheckCircle2, AlertCircle } from "lucide-react";
import Header from "../components/Header";
import "bootstrap/dist/css/bootstrap.min.css";
import { useAuth } from "../context/AuthContext";

function ModifierDossier() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { authFetch } = useAuth();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const [form, setForm] = useState({
    nom: "",
    espece: "",
    date_naissance: "",
    sexe: "",
    proprietaire: { nom: "", telephone: "", courriel: "" },
  });

  useEffect(() => {
    async function load() {
      setError(null);
      try {
        const res = await authFetch(`http://127.0.0.1:8000/api/dossier/${id}/`);
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Erreur");
        const d = data.dossier;
        setForm({
          nom: d.nom || "",
          espece: d.espece || "",
          date_naissance: "",
          sexe: d.sexe || "",
          proprietaire: { nom: d.proprietaire || "", telephone: d.numero_telephone || "", courriel: d.courriel || "" },
        });
      } catch (err) {
        setError(String(err));
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [authFetch, id]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    if (name.startsWith("prop_")) {
      setForm((f) => ({ ...f, proprietaire: { ...f.proprietaire, [name.replace("prop_", "")]: value } }));
    } else {
      setForm((f) => ({ ...f, [name]: value }));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      const payload = {
        nom: form.nom,
        espece: form.espece,
        date_naissance: form.date_naissance || undefined,
        sexe: form.sexe,
        proprietaire: form.proprietaire,
      };
      const res = await authFetch(`http://127.0.0.1:8000/api/dossier/${id}/`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Erreur lors de la mise à jour");
      setSuccess(true);
    } catch (err) {
      setError(String(err));
    }
  };

  if (loading) {
    return (
      <>
        <Header />
        <Container className="py-5 text-center">
          <Spinner animation="border" role="status">
            <span className="visually-hidden">Chargement...</span>
          </Spinner>
        </Container>
      </>
    );
  }

  return (
    <>
      <Header />
      <Container className="py-4">
        <Button
          variant="link"
          onClick={() => navigate(`/dossier/${id}`)}
          className="mb-4 text-decoration-none"
        >
          <ChevronLeft size={20} /> Retour au dossier
        </Button>

        <Row className="justify-content-center">
          <Col lg={8}>
            <Card className="shadow-lg border-0">
              <Card.Header
                className="border-0"
                style={{ background: "linear-gradient(135deg, #0f766e 0%, #0ea5e9 100%)", color: "white" }}
              >
                <Card.Title className="mb-0 d-flex align-items-center gap-2">
                  <Save size={22} />
                  Mettre à jour le dossier
                </Card.Title>
              </Card.Header>
              <Card.Body className="p-4">
                {error && (
                  <Alert variant="danger" className="d-flex align-items-center gap-2">
                    <AlertCircle size={18} /> {error}
                  </Alert>
                )}
                {success && (
                  <Alert variant="success" className="d-flex align-items-center justify-content-between">
                    <div className="d-flex align-items-center gap-2">
                      <CheckCircle2 size={18} />
                      Le dossier a été mis à jour avec succès.
                    </div>
                    <div className="d-flex gap-2">
                      <Button size="sm" variant="outline-success" onClick={() => navigate("/")}>
                        Accueil
                      </Button>
                      <Button size="sm" variant="success" onClick={() => navigate(`/dossier/${id}`)}>
                        Voir le dossier
                      </Button>
                    </div>
                  </Alert>
                )}

                <Form onSubmit={handleSubmit}>
                  <h5 className="fw-bold mb-3">Animal</h5>
                  <Row>
                    <Col md={6}>
                      <Form.Group className="mb-3">
                        <Form.Label className="fw-bold">Nom de l'animal *</Form.Label>
                        <Form.Control
                          name="nom"
                          placeholder="Ex: Rex, Luna..."
                          value={form.nom}
                          onChange={handleChange}
                          required
                        />
                      </Form.Group>
                    </Col>
                    <Col md={6}>
                      <Form.Group className="mb-3">
                        <Form.Label className="fw-bold">Espèce *</Form.Label>
                        <Form.Control
                          name="espece"
                          placeholder="Ex: Chien, Chat"
                          value={form.espece}
                          onChange={handleChange}
                          required
                        />
                      </Form.Group>
                    </Col>
                  </Row>

                  <Row>
                    <Col md={6}>
                      <Form.Group className="mb-3">
                        <Form.Label className="fw-bold">Date de naissance</Form.Label>
                        <Form.Control
                          type="date"
                          name="date_naissance"
                          value={form.date_naissance}
                          onChange={handleChange}
                        />
                      </Form.Group>
                    </Col>
                    <Col md={6}>
                      <Form.Group className="mb-3">
                        <Form.Label className="fw-bold">Sexe *</Form.Label>
                        <Form.Select name="sexe" value={form.sexe} onChange={handleChange} required>
                          <option value="MALE">Mâle</option>
                          <option value="FEMELLE">Femelle</option>
                        </Form.Select>
                      </Form.Group>
                    </Col>
                  </Row>

                  <hr className="my-4" />
                  <h5 className="fw-bold mb-3">Propriétaire</h5>
                  <Form.Group className="mb-3">
                    <Form.Label className="fw-bold">Nom *</Form.Label>
                    <Form.Control
                      name="prop_nom"
                      placeholder="Nom du propriétaire"
                      value={form.proprietaire.nom}
                      onChange={handleChange}
                      required
                    />
                  </Form.Group>
                  <Row>
                    <Col md={6}>
                      <Form.Group className="mb-3">
                        <Form.Label className="fw-bold">Téléphone</Form.Label>
                        <Form.Control
                          name="prop_telephone"
                          placeholder="Ex: 06 12 34 56 78"
                          value={form.proprietaire.telephone}
                          onChange={handleChange}
                        />
                      </Form.Group>
                    </Col>
                    <Col md={6}>
                      <Form.Group className="mb-3">
                        <Form.Label className="fw-bold">Courriel</Form.Label>
                        <Form.Control
                          type="email"
                          name="prop_courriel"
                          placeholder="Ex: proprietaire@email.com"
                          value={form.proprietaire.courriel}
                          onChange={handleChange}
                        />
                      </Form.Group>
                    </Col>
                  </Row>

                  <div className="d-flex gap-2 mt-3">
                    <Button type="submit" variant="primary" className="fw-bold d-flex align-items-center gap-2">
                      <Save size={18} />
                      Enregistrer les modifications
                    </Button>
                    <Button variant="outline-secondary" onClick={() => navigate(`/dossier/${id}`)}>
                      Annuler
                    </Button>
                  </div>
                </Form>
              </Card.Body>
            </Card>
          </Col>
        </Row>
      </Container>
    </>
  );
}

export default ModifierDossier;
