import React, { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Container, Row, Col, Card, Button, Form, Alert, Spinner, Badge } from "react-bootstrap";
import { Plus, ChevronLeft, Pill, Calendar, Stethoscope, ClipboardPlus, Clock3 } from "lucide-react";
import Header from "../components/Header";
import "bootstrap/dist/css/bootstrap.min.css";
import { useAuth } from "../context/AuthContext";

function AjouterConsultation() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { authFetch } = useAuth();
  const [form, setForm] = useState({ date: "", motif: "", diagnostic: "" });
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const [loading, setLoading] = useState(false);
  const [showPrescription, setShowPrescription] = useState(false);
  const [prescription, setPrescription] = useState({ medicament: "", posologie: "", duree: "", notes: "" });

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setSuccess(false);
    if (!form.date || !form.motif) {
      setError("La date et le motif sont obligatoires.");
      return;
    }

    setLoading(true);
    try {
      const payload = { ...form };
      if (showPrescription && prescription.medicament) {
        payload.prescriptions = [prescription];
      }

      const res = await authFetch(`http://127.0.0.1:8000/api/dossier/${id}/consultation/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Erreur lors de la création");
      setSuccess(true);
      setTimeout(() => navigate(`/dossier/${id}`), 1500);
    } catch (err) {
      setError(String(err));
    } finally {
      setLoading(false);
    }
  };

  const togglePrescription = () => setShowPrescription((s) => !s);

  const handlePrescriptionChange = (e) => setPrescription((p) => ({ ...p, [e.target.name]: e.target.value }));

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

        <Card className="shadow-lg border-0 mb-4">
          <Card.Header style={{ background: "linear-gradient(135deg, #0f766e 0%, #0ea5e9 100%)", color: "white" }} className="border-0">
            <Card.Title className="mb-0 d-flex flex-wrap align-items-center gap-2" style={{ fontSize: "1.4rem" }}>
              <ClipboardPlus size={26} />
              Nouvelle consultation
              <Badge bg="light" text="dark" className="ms-auto">Dossier #{id}</Badge>
            </Card.Title>
          </Card.Header>
          <Card.Body className="p-4">
            {error && <Alert variant="danger" onClose={() => setError(null)} dismissible className="d-flex align-items-center gap-2"> {error}</Alert>}
            {success && <Alert variant="success">Consultation ajoutée avec succès !</Alert>}

            <Row className="g-3">
              <Col md={6}>
                <Form onSubmit={handleSubmit}>
                  <Form.Group className="mb-3">
                    <Form.Label className="fw-bold d-flex align-items-center gap-2">
                      <Calendar size={18} color="#0f766e" />
                      Date de la consultation
                    </Form.Label>
                    <Form.Control
                      type="date"
                      name="date"
                      value={form.date}
                      onChange={handleChange}
                      required
                    />
                  </Form.Group>

                  <Form.Group className="mb-3">
                    <Form.Label className="fw-bold d-flex align-items-center gap-2">
                      <Stethoscope size={18} color="#0f766e" />
                      Motif
                    </Form.Label>
                    <Form.Control
                      type="text"
                      name="motif"
                      placeholder="Ex: Contrôle de routine, infection, blessure..."
                      value={form.motif}
                      onChange={handleChange}
                      required
                    />
                  </Form.Group>

                  <Form.Group className="mb-4">
                    <Form.Label className="fw-bold">Diagnostic</Form.Label>
                    <Form.Control
                      as="textarea"
                      rows={4}
                      name="diagnostic"
                      placeholder="Diagnostic et observations..."
                      value={form.diagnostic}
                      onChange={handleChange}
                    />
                  </Form.Group>

                  <Button 
                    type="submit"
                    variant="primary"
                    size="lg"
                    disabled={loading}
                    className="w-100 fw-bold d-flex align-items-center justify-content-center gap-2"
                  >
                    {loading ? (
                      <>
                        <Spinner animation="border" size="sm" />
                        Enregistrement...
                      </>
                    ) : (
                      <>
                        <Plus size={20} />
                        Ajouter la consultation
                      </>
                    )}
                  </Button>
                </Form>
              </Col>

              <Col md={6}>
                <Card className="h-100 border-0 shadow-sm">
                  <Card.Body>
                    <div className="d-flex align-items-center justify-content-between mb-3">
                      <div className="d-flex align-items-center gap-2">
                        <Pill size={18} color="#0f766e" />
                        <h6 className="mb-0 fw-bold">Prescription</h6>
                      </div>
                      <Badge bg="info" className="rounded-pill">
                        <Clock3 size={14} className="me-1" />
                        Optionnel
                      </Badge>
                    </div>
                    <p className="text-muted small">
                      Ajoutez une prescription si nécessaire. Vous pouvez toujours la modifier plus tard depuis le dossier.
                    </p>
                    <Button 
                      variant={showPrescription ? "outline-danger" : "outline-primary"}
                      onClick={togglePrescription}
                      className="w-100 fw-bold mb-3 d-flex align-items-center justify-content-center gap-2"
                    >
                      <Pill size={18} />
                      {showPrescription ? "Retirer la prescription" : "Ajouter une prescription"}
                    </Button>

                    {showPrescription && (
                      <div>
                        <Form.Group className="mb-3">
                          <Form.Label className="fw-bold" style={{ fontSize: "0.9rem" }}>Médicament</Form.Label>
                          <Form.Control
                            type="text"
                            name="medicament"
                            placeholder="Nom du médicament"
                            value={prescription.medicament}
                            onChange={handlePrescriptionChange}
                          />
                        </Form.Group>

                        <Form.Group className="mb-3">
                          <Form.Label className="fw-bold" style={{ fontSize: "0.9rem" }}>Posologie</Form.Label>
                          <Form.Control
                            type="text"
                            name="posologie"
                            placeholder="Ex: 2 comprimés x 3 par jour"
                            value={prescription.posologie}
                            onChange={handlePrescriptionChange}
                          />
                        </Form.Group>

                        <Form.Group className="mb-3">
                          <Form.Label className="fw-bold" style={{ fontSize: "0.9rem" }}>Durée</Form.Label>
                          <Form.Control
                            type="text"
                            name="duree"
                            placeholder="Ex: 7 jours"
                            value={prescription.duree}
                            onChange={handlePrescriptionChange}
                          />
                        </Form.Group>

                        <Form.Group>
                          <Form.Label className="fw-bold" style={{ fontSize: "0.9rem" }}>Notes</Form.Label>
                          <Form.Control
                            as="textarea"
                            rows={2}
                            name="notes"
                            placeholder="Notes additionnelles..."
                            value={prescription.notes}
                            onChange={handlePrescriptionChange}
                          />
                        </Form.Group>
                      </div>
                    )}
                  </Card.Body>
                </Card>
              </Col>
            </Row>
          </Card.Body>
        </Card>
      </Container>
    </>
  );
}

export default AjouterConsultation;
