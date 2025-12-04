import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Container, Row, Col, Card, Button, Spinner, Alert, Badge } from "react-bootstrap";
import { Eye, ChevronLeft, Plus, Layers, Clock3, Stethoscope } from "lucide-react";
import Header from "../components/Header";
import "bootstrap/dist/css/bootstrap.min.css";
import { useAuth } from "../context/AuthContext";

function AfficherDossiers() {
  const navigate = useNavigate();
  const [dossiers, setDossiers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const { authFetch, permissions } = useAuth();

  useEffect(() => {
    async function load() {
      setError(null);
      try {
        const res = await authFetch("http://127.0.0.1:8000/api/dossier/");
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Erreur lors de la récupération des dossiers");
        setDossiers(data || []);
      } catch (err) {
        setError(String(err));
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [authFetch]);

  if (loading) return (
    <>
      <Header />
      <Container className="py-5 text-center">
        <Spinner animation="border" role="status">
          <span className="visually-hidden">Chargement...</span>
        </Spinner>
      </Container>
    </>
  );

  if (error) return (
    <>
      <Header />
      <Container className="py-5">
        <Alert variant="danger">{error}</Alert>
      </Container>
    </>
  );

  return (
    <>
      <Header />
      <Container className="py-4">
        <div className="d-flex justify-content-between align-items-center mb-4">
          <Button 
            variant="link" 
            onClick={() => navigate("/")}
            className="text-decoration-none"
          >
            <ChevronLeft size={20} /> Retour à l'accueil
          </Button>
          {permissions.canCreateDossier && (
            <Button 
              variant="success"
              onClick={() => navigate("/creer")}
              className="d-flex align-items-center gap-2"
            >
              <Plus size={18} />
              Nouveau dossier
            </Button>
          )}
        </div>

        <Card className="shadow-lg border-0 mb-4">
          <Card.Body className="d-flex flex-wrap align-items-center gap-3">
            <div className="d-flex align-items-center gap-3">
              <div className="icon-circle bg-primary-subtle">
                <Layers color="#0f766e" size={20} />
              </div>
              <div>
                <h2 className="mb-0 fw-bold">Tous les dossiers médicaux</h2>
                <small className="text-muted">Vue d’ensemble des patients et propriétaires</small>
              </div>
            </div>
            <div className="ms-auto d-flex gap-2 flex-wrap">
              <Badge bg="info" className="rounded-pill px-3 py-2">
                <Clock3 size={14} className="me-1" />
                Mis à jour en direct
              </Badge>
              <Badge bg="light" text="dark" className="rounded-pill px-3 py-2">
                {dossiers.length} dossier(s)
              </Badge>
            </div>
          </Card.Body>
        </Card>

        {dossiers && dossiers.length > 0 ? (
          <Row className="g-3">
            {dossiers.map((d) => (
              <Col md={6} lg={4} key={d.id}>
                <Card className="h-100 shadow-sm border-0 action-tile" style={{ borderRadius: "16px" }}>
                  <Card.Body>
                    <div className="d-flex align-items-start justify-content-between mb-2">
                      <div>
                        <h5 className="card-title mb-0 d-flex align-items-center gap-2">
                          <span role="img" aria-label="paw">🐾</span>
                          {d.nom}
                        </h5>
                        <small className="text-muted">ID: {d.dossier_id || d.id}</small>
                      </div>
                      <Badge bg="secondary">{d.espece}</Badge>
                    </div>
                    <div className="mb-2 text-muted small">
                      <div><strong>Âge:</strong> {d.age || "?"} ans</div>
                      <div><strong>Sexe:</strong> {d.sexe === "MALE" ? "♂ Mâle" : "♀ Femelle"}</div>
                      <div className="d-flex align-items-center gap-1 mt-1">
                        <Stethoscope size={14} />
                        <span><strong>Propriétaire:</strong> {d.proprietaire || "N/A"}</span>
                      </div>
                    </div>
                    <Button 
                      variant="primary" 
                      size="sm"
                      onClick={() => navigate(`/dossier/${d.id}`)}
                      className="w-100 d-flex align-items-center justify-content-center gap-2 mt-3"
                    >
                      <Eye size={16} />
                      Voir détails
                    </Button>
                  </Card.Body>
                </Card>
              </Col>
            ))}
          </Row>
        ) : (
          <Alert variant="info" className="text-center py-5">
            <p className="mb-3" style={{ color: "#666", fontSize: "1.1rem" }}>
              Aucun dossier médical enregistré
            </p>
            {permissions.canCreateDossier && (
              <Button 
                variant="primary"
                onClick={() => navigate("/creer")}
                className="d-flex align-items-center gap-2"
              >
                <Plus size={18} />
                Créer le premier dossier
              </Button>
            )}
          </Alert>
        )}
      </Container>
    </>
  );
}

export default AfficherDossiers;
