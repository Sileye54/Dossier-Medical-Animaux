import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Container, Row, Col, Card, Button, Form, Alert, Spinner, Badge } from "react-bootstrap";
import { Search, ChevronLeft, Plus, Edit3, Mail, Phone, Users } from "lucide-react";
import Header from "../components/Header";
import "bootstrap/dist/css/bootstrap.min.css";

function ConsulterDossier() {
  const [query, setQuery] = useState("");
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);

  const navigate = useNavigate();

  const fetchResults = async (term, { autoOpen } = { autoOpen: false }) => {
    setLoading(true);
    setError(null);
    setResults(null);
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/dossier/search/?q=${encodeURIComponent(term)}&limit=30`);
      const data = await res.json();
      if (!res.ok) {
        setError(data.error || "Erreur lors de la recherche");
      } else {
        if (autoOpen && data.results && data.results.length === 1) {
          const single = data.results[0];
          navigate(`/dossier/${single.dossier_id || single.id}`);
        } else {
          setResults(data.results || []);
        }
      }
    } catch (err) {
      console.error(err);
      setError("Erreur réseau: impossible de contacter le serveur");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!query.trim()) {
      setError("Veuillez saisir un terme de recherche (ID, nom de l'animal ou nom du propriétaire).");
      return;
    }
    fetchResults(query.trim(), { autoOpen: true });
  };

  useEffect(() => {
    const term = query.trim();
    if (!term) {
      setResults(null);
      setLoading(false);
      return;
    }
    const timer = setTimeout(() => {
      fetchResults(term, { autoOpen: false });
    }, 350);
    return () => clearTimeout(timer);
  }, [query]);

  const loadFull = (item) => {
    navigate(`/dossier/${item.dossier_id || item.id}`);
  };

  return (
    <>
      <Header />
      <Container className="py-4">
        <Button 
          variant="link" 
          onClick={() => navigate("/")}
          className="mb-4 text-decoration-none"
        >
          <ChevronLeft size={20} /> Retour à l'accueil
        </Button>

        {/* Search Card */}
        <Card className="mb-5 shadow-lg border-0">
          <Card.Header style={{ background: "linear-gradient(135deg, #0f766e 0%, #0ea5e9 100%)", color: "white" }} className="border-0">
            <Card.Title className="mb-0 d-flex align-items-center gap-2" style={{ fontSize: "1.5rem" }}>
              <Search size={28} />
              Rechercher un dossier
            </Card.Title>
          </Card.Header>
          <Card.Body className="p-4">
            <Form onSubmit={handleSubmit}>
              <Form.Group className="mb-3">
                <div className="d-flex align-items-center justify-content-between">
                  <Form.Label className="fw-bold mb-0">Recherche</Form.Label>
                  {query.trim() && (
                    <small className="text-muted d-flex align-items-center gap-1">
                      <Spinner animation="grow" size="sm" role="status" style={{ width: "0.8rem", height: "0.8rem" }}>
                        <span className="visually-hidden">Loading...</span>
                      </Spinner>
                      Mise à jour en direct
                    </small>
                  )}
                </div>
                <Form.Control
                  type="text"
                  placeholder="ID, nom de l'animal ou nom du propriétaire..."
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  size="lg"
                  className="border-2"
                />
              </Form.Group>
              <Button 
                type="submit" 
                variant="primary" 
                size="lg"
                disabled={loading}
                className="w-100 fw-bold"
              >
                {loading ? (
                  <>
                    <Spinner animation="border" size="sm" className="me-2" />
                    Recherche en cours...
                  </>
                ) : (
                  <>
                    <Search size={20} className="me-2" />
                    Rechercher
                  </>
                )}
              </Button>
            </Form>
          </Card.Body>
        </Card>

        {/* Error Alert */}
        {error && (
          <Alert variant="danger" dismissible onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        {/* Results */}
        {results && results.length > 0 && (
          <div>
            <h4 className="mb-3 fw-bold">
              Résultats <Badge bg="info">{results.length}</Badge>
            </h4>
            <Row className="g-3">
              {results.map((r) => (
                <Col md={6} lg={4} key={r.id}>
                  <Card className="h-100 shadow-sm border-0 hover-shadow" style={{ transition: "all 0.3s ease" }}>
                    <Card.Body>
                      <div className="mb-2 d-flex align-items-start justify-content-between">
                        <h5 className="card-title mb-0">🐾 {r.nom}</h5>
                        <Badge bg="secondary">{r.espece}</Badge>
                      </div>
                      <p className="text-muted mb-2" style={{ fontSize: "0.9rem" }}>
                        {r.dossier_id ? `ID: ${r.dossier_id}` : `ID: ${r.id}`}
                      </p>
                      <hr />
                      <div className="mb-2 d-flex align-items-center gap-2">
                        <Users size={16} color="#666" />
                        <small style={{ color: "#666" }}>
                          <strong>Propriétaire:</strong> {r.proprietaire}
                        </small>
                      </div>
                      <div className="d-flex gap-2 mt-3">
                        <Button 
                          variant="primary" 
                          size="sm"
                          onClick={() => loadFull(r)}
                          className="flex-grow-1"
                        >
                          Voir détails
                        </Button>
                      </div>
                    </Card.Body>
                  </Card>
                </Col>
              ))}
            </Row>
          </div>
        )}

        {/* No Results */}
        {results && results.length === 0 && !loading && (
          <Alert variant="info" className="text-center py-5">
            <p className="mb-0" style={{ color: "#666", fontSize: "1.1rem" }}>
              Aucun dossier ne correspond à votre recherche.
            </p>
          </Alert>
        )}
      </Container>
    </>
  );
}

export default ConsulterDossier;
