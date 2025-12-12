import React, { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Container, Row, Col, Card, Button, Form, Alert, Spinner, Badge } from "react-bootstrap";
import { Search, ChevronLeft, Users } from "lucide-react";
import Header from "../components/Header";
import "bootstrap/dist/css/bootstrap.min.css";
import { useAuth } from "../context/AuthContext";

function ConsulterDossier() {
  const [query, setQuery] = useState("");
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState([]);
  const [filters, setFilters] = useState({ espece: "", sexe: "", proprietaire: "" });
  const [especes, setEspeces] = useState([]);
  const [showFilters, setShowFilters] = useState(false);

  const navigate = useNavigate();
  const { authFetch } = useAuth();

  const fetchResults = useCallback(async (term, { autoOpen } = { autoOpen: false }) => {
    setLoading(true);
    setError(null);
    setResults([]);
    try {
      const res = await authFetch(`http://127.0.0.1:8000/api/dossier/search/?q=${encodeURIComponent(term)}&limit=30`);
      const data = await res.json();
      if (!res.ok) {
        setError(data.error || "Erreur lors de la recherche");
      } else {
        if (autoOpen && data.results && data.results.length === 1) {
          const single = data.results[0];
          navigate(`/dossier/${single.dossier_id || single.id}`);
        } else {
          const list = data.results || [];
          setResults(list);
          const uniqueEspeces = [...new Set(list.map((r) => r.espece).filter(Boolean))];
          setEspeces(uniqueEspeces);
        }
      }
    } catch (err) {
        console.error(err);
        setError("Erreur réseau: impossible de contacter le serveur");
    } finally {
      setLoading(false);
    }
  }, [authFetch, navigate]);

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
      setResults([]);
      setLoading(false);
      return;
    }
    const timer = setTimeout(() => {
      fetchResults(term, { autoOpen: false });
    }, 350);
    return () => clearTimeout(timer);
  }, [fetchResults, query]);

  const filteredResults = results.filter((r) => {
    const byEspece = filters.espece ? r.espece === filters.espece : true;
    const bySexe = filters.sexe ? (r.sexe || "").toUpperCase() === filters.sexe.toUpperCase() : true;
    const byProprio = filters.proprietaire
      ? (r.proprietaire || "").toLowerCase().includes(filters.proprietaire.toLowerCase())
      : true;
    return byEspece && bySexe && byProprio;
  });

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
            <Card.Title className="mb-0 d-flex align-items-center gap-2" style={{ fontSize: "1.5rem", color: "white" }}>
              <Search size={28} />
              Rechercher un dossier
            </Card.Title>
          </Card.Header>
          <Card.Body className="p-4">
            <Form onSubmit={handleSubmit}>
              <Form.Group className="mb-3">
                <div className="d-flex align-items-center justify-content-between">
                  <Form.Label className="fw-bold mb-0">Recherche</Form.Label>
                  <Button
                    variant={showFilters ? "primary" : "outline-secondary"}
                    size="sm"
                    onClick={() => setShowFilters((prev) => !prev)}
                  >
                    {showFilters ? "Masquer les filtres" : "Filtres"}
                  </Button>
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
              {showFilters && (
                <Row className="g-3 mb-3">
                  <Col md={4} sm={6}>
                    <Form.Group className="mb-0">
                      <Form.Label>Filtrer par espèce</Form.Label>
                      <Form.Select
                        value={filters.espece}
                        onChange={(e) => setFilters({ ...filters, espece: e.target.value })}
                      >
                        <option value="">Toutes</option>
                        {especes.map((espece) => (
                          <option key={espece} value={espece}>{espece}</option>
                        ))}
                      </Form.Select>
                    </Form.Group>
                  </Col>
                  <Col md={4} sm={6}>
                    <Form.Group className="mb-0">
                      <Form.Label>Filtrer par sexe</Form.Label>
                      <Form.Select
                        value={filters.sexe}
                        onChange={(e) => setFilters({ ...filters, sexe: e.target.value })}
                      >
                        <option value="">Tous</option>
                        <option value="MALE">Mâle</option>
                        <option value="FEMELLE">Femelle</option>
                      </Form.Select>
                    </Form.Group>
                  </Col>
                  <Col md={4} sm={12}>
                    <Form.Group className="mb-0">
                      <Form.Label>Filtrer par propriétaire</Form.Label>
                      <Form.Control
                        type="text"
                        value={filters.proprietaire}
                        onChange={(e) => setFilters({ ...filters, proprietaire: e.target.value })}
                        placeholder="Nom du propriétaire"
                      />
                    </Form.Group>
                    <Button
                      variant="outline-secondary"
                      onClick={() => setFilters({ espece: "", sexe: "", proprietaire: "" })}
                      className="mt-2 w-100"
                    >
                      Réinitialiser les filtres
                    </Button>
                  </Col>
                </Row>
              )}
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

        {/* Results + filtres */}
        {results && (
          <div>
            <h4 className="mb-3 fw-bold">
              Résultats <Badge bg="info">{filteredResults.length}</Badge>
            </h4>
            <Row className="g-3">
              {filteredResults.map((r) => (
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
        {results && results.length === 0 && !loading && null}
      </Container>
    </>
  );
}

export default ConsulterDossier;
