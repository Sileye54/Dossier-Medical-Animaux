import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Container, Form, Button, Card, Row, Col, Alert, ListGroup, Spinner } from "react-bootstrap";
import { ChevronLeft, Plus, Search, CheckCircle2 } from "lucide-react";
import Header from "../components/Header";
import "bootstrap/dist/css/bootstrap.min.css";
import { useAuth } from "../context/AuthContext";

function CreerDossier() {
  const navigate = useNavigate();
  const { authFetch } = useAuth();
  const [form, setForm] = useState({
    nom: "",
    espece: "",
    date_naissance: "",
    sexe: "MALE",
    proprietaire: "",
    numero_telephone: "",
    courriel: ""
  });
  const [ownerMode, setOwnerMode] = useState("new");
  const [ownerQuery, setOwnerQuery] = useState("");
  const [ownerResults, setOwnerResults] = useState([]);
  const [ownerLoading, setOwnerLoading] = useState(false);
  const [selectedOwner, setSelectedOwner] = useState(null);
  const [success, setSuccess] = useState(false);
  const [newDossierId, setNewDossierId] = useState(null);
  const [error, setError] = useState(null);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const selectOwner = (owner) => {
    setSelectedOwner(owner);
    setForm({
      ...form,
      proprietaire: owner.nom || "",
      numero_telephone: owner.telephone || "",
      courriel: owner.courriel || "",
    });
  };

  const handleSelectOwner = (event, owner) => {
    if (event?.preventDefault) event.preventDefault();
    if (event?.stopPropagation) event.stopPropagation();
    selectOwner(owner);
  };

  useEffect(() => {
    if (ownerMode !== "existing") return;
    const term = ownerQuery.trim();
    if (term.length < 2) {
      setOwnerResults([]);
      setOwnerLoading(false);
      return;
    }
    const timer = setTimeout(async () => {
      setOwnerLoading(true);
      try {
        const res = await authFetch(`http://127.0.0.1:8000/api/proprietaires/search/?q=${encodeURIComponent(term)}&limit=15`);
        const data = await res.json();
        setOwnerResults(data.results || []);
      } catch (err) {
        console.error(err);
      } finally {
        setOwnerLoading(false);
      }
    }, 250);
    return () => clearTimeout(timer);
  }, [authFetch, ownerMode, ownerQuery]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setSuccess(false);
    setNewDossierId(null);
    if (ownerMode === "existing" && !selectedOwner) {
      setError("Sélectionnez un propriétaire existant ou choisissez l’option nouveau.");
      return;
    }
    try {
      const payload = {
        ...(selectedOwner ? { proprietaire_id: selectedOwner.id } : {}),
        proprietaire: {
          nom: form.proprietaire,
          telephone: form.numero_telephone,
          courriel: form.courriel
        },
        patient: {
          nom: form.nom,
          espece: form.espece,
          date_naissance: form.date_naissance,
          sexe: form.sexe
        }
      };

      const res = await authFetch("http://127.0.0.1:8000/api/dossier/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (res.ok) {
        setSuccess(true);
        setNewDossierId(data.patient_id || data.id || null);
        setForm({ nom: "", espece: "", date_naissance: "", sexe: "MALE", proprietaire: "", numero_telephone: "", courriel: "" });
        setOwnerMode("new");
        setOwnerQuery("");
        setOwnerResults([]);
        setSelectedOwner(null);
      } else {
        setError(data.error || "Erreur lors de la création du dossier");
      }
    } catch (err) {
      console.error(err);
      setError("Erreur réseau lors de la création du dossier");
    }
  };

  return (
    <>
      <Header />
      <Container className="py-5">
        <Row className="mb-4">
          <Col md={8} className="offset-md-2">
            <Button 
              variant="link" 
              onClick={() => navigate("/")}
              className="mb-3 text-decoration-none"
            >
              <ChevronLeft size={20} /> Retour à l'accueil
            </Button>

            <Card className="shadow-lg border-0">
              <Card.Header style={{ background: "linear-gradient(135deg, #0f766e 0%, #0ea5e9 100%)", color: "white" }} className="border-0">
                <Card.Title className="mb-0 d-flex align-items-center gap-2" style={{ fontSize: "1.5rem", fontWeight: "800", color: "white" }}>
                  <Plus size={28} />
                  Créer un Dossier Médical
                </Card.Title>
              </Card.Header>

              <Card.Body className="p-4">
                {success && (
                  <Alert variant="success" dismissible onClose={() => { setSuccess(false); setNewDossierId(null); }}>
                    <div className="d-flex flex-column gap-2">
                      <div className="fw-bold">✓ Dossier créé avec succès !</div>
                      <div className="d-flex flex-wrap gap-2">
                        <Button variant="outline-primary" size="sm" onClick={() => navigate("/")}>
                          Retour à l'accueil
                        </Button>
                        {newDossierId && (
                          <Button variant="primary" size="sm" onClick={() => navigate(`/dossier/${newDossierId}`)}>
                            Voir le dossier
                          </Button>
                        )}
                      </div>
                    </div>
                  </Alert>
                )}
                {error && (
                  <Alert variant="danger" dismissible onClose={() => setError(null)}>
                    ✗ {error}
                  </Alert>
                )}

                <Form onSubmit={handleSubmit}>
                  <h5 className="mb-3 fw-bold">Informations de l'Animal</h5>
                  
                  <Row>
                    <Col md={6}>
                      <Form.Group className="mb-3">
                        <Form.Label className="fw-bold">Nom de l'animal *</Form.Label>
                        <Form.Control
                          type="text"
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
                          type="text"
                          name="espece"
                          placeholder="Ex: Chien, Chat, Lapin..."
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
                        <Form.Label className="fw-bold">Date de naissance *</Form.Label>
                        <Form.Control
                          type="date"
                          name="date_naissance"
                          value={form.date_naissance}
                          onChange={handleChange}
                          required
                        />
                      </Form.Group>
                    </Col>
                    <Col md={6}>
                      <Form.Group className="mb-3">
                        <Form.Label className="fw-bold">Sexe *</Form.Label>
                        <Form.Select
                          name="sexe"
                          value={form.sexe}
                          onChange={handleChange}
                          required
                        >
                          <option value="MALE">Mâle</option>
                          <option value="FEMELLE">Femelle</option>
                        </Form.Select>
                      </Form.Group>
                    </Col>
                  </Row>

                  <hr className="my-4" />
                  <div className="d-flex align-items-center justify-content-between">
                    <h5 className="mb-3 fw-bold">Propriétaire</h5>
                    <div className="btn-group">
                      <Button
                        variant={ownerMode === "new" ? "primary" : "outline-primary"}
                        size="sm"
                        type="button"
                        onClick={() => {
                          setOwnerMode("new");
                          setSelectedOwner(null);
                          setOwnerQuery("");
                        }}
                      >
                        Nouveau
                      </Button>
                      <Button
                        variant={ownerMode === "existing" ? "primary" : "outline-primary"}
                        size="sm"
                        type="button"
                        onClick={() => {
                          setOwnerMode("existing");
                          setSelectedOwner(null);
                        }}
                      >
                        Existant
                      </Button>
                    </div>
                  </div>

                  {ownerMode === "existing" && (
                    <Card className="mb-3 border-0 shadow-sm">
                      <Card.Body className="p-3">
                        <Form.Group className="mb-2">
                        <Form.Label className="fw-bold d-flex align-items-center gap-2">
                          <Search size={16} /> Rechercher un propriétaire
                        </Form.Label>
                        <Form.Control
                          type="text"
                          placeholder="Nom, téléphone ou email..."
                          value={ownerQuery}
                          onChange={(e) => setOwnerQuery(e.target.value)}
                          onKeyDown={(e) => {
                            if (e.key === "Enter") {
                              e.preventDefault();
                            }
                          }}
                        />
                        <small className="text-muted">Tapez au moins 2 caractères pour lancer la recherche.</small>
                      </Form.Group>

                        {ownerLoading && (
                          <div className="d-flex align-items-center gap-2 text-muted mb-2">
                            <Spinner animation="border" size="sm" /> Recherche des propriétaires...
                          </div>
                        )}

                        <ListGroup variant="flush">
                          {ownerResults.map((o) => (
                            <ListGroup.Item
                              key={o.id}
                              action
                              active={selectedOwner?.id === o.id}
                              onClick={(e) => handleSelectOwner(e, o)}
                              onMouseDown={(e) => e.preventDefault()}
                              className="d-flex align-items-center justify-content-between"
                            >
                              <div>
                                <div className="fw-bold">{o.nom}</div>
                                <small className="text-muted">
                                  {o.telephone || "Téléphone N/D"} · {o.courriel || "Email N/D"}
                                </small>
                              </div>
                              {selectedOwner?.id === o.id && <CheckCircle2 size={18} />}
                            </ListGroup.Item>
                          ))}
                          {!ownerLoading && ownerQuery.trim().length >= 2 && ownerResults.length === 0 && (
                            <ListGroup.Item className="text-muted">Aucun propriétaire trouvé.</ListGroup.Item>
                          )}
                        </ListGroup>
                      </Card.Body>
                    </Card>
                  )}

                  {ownerMode === "new" && (
                    <>
                      <Form.Group className="mb-3">
                        <Form.Label className="fw-bold">Nom du propriétaire *</Form.Label>
                        <Form.Control
                          type="text"
                          name="proprietaire"
                          placeholder="Ex: Jean Dupont"
                          value={form.proprietaire}
                          onChange={handleChange}
                          required
                        />
                      </Form.Group>

                      <Row>
                        <Col md={6}>
                          <Form.Group className="mb-3">
                            <Form.Label className="fw-bold">Numéro de téléphone *</Form.Label>
                            <Form.Control
                              type="tel"
                              name="numero_telephone"
                              placeholder="Ex: 0123456789"
                              value={form.numero_telephone}
                              onChange={handleChange}
                              required
                            />
                          </Form.Group>
                        </Col>
                        <Col md={6}>
                          <Form.Group className="mb-3">
                            <Form.Label className="fw-bold">Email *</Form.Label>
                            <Form.Control
                              type="email"
                              name="courriel"
                              placeholder="Ex: jean@example.com"
                              value={form.courriel}
                              onChange={handleChange}
                              required
                            />
                          </Form.Group>
                        </Col>
                      </Row>
                    </>
                  )}

                  <div className="d-flex gap-2 pt-3">
                    <Button 
                      variant="primary" 
                      type="submit"
                      size="lg"
                      className="fw-bold flex-grow-1"
                    >
                      <Plus size={20} className="me-2" />
                      Créer le Dossier
                    </Button>
                    <Button 
                      variant="outline-secondary" 
                      onClick={() => navigate("/")}
                      size="lg"
                    >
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

export default CreerDossier;
