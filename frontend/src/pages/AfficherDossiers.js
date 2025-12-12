import React, { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { Container, Row, Col, Card, Button, Spinner, Alert, Badge, Form, InputGroup } from "react-bootstrap";
import { Eye, ChevronLeft, Plus, Layers, Filter, Search, Download, X } from "lucide-react";
import Header from "../components/Header";
import "bootstrap/dist/css/bootstrap.min.css";
import { useAuth } from "../context/AuthContext";

function AfficherDossiers() {
  const navigate = useNavigate();
  const [dossiers, setDossiers] = useState([]);
  const [tousLesDossiers, setTousLesDossiers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showFilters, setShowFilters] = useState(false);
  const [filters, setFilters] = useState({
    recherche: '',
    nom: '',
    espece: '',
    sexe: '',
    dossier_id: '',
    proprietaire_nom: ''
  });
  const [especesDisponibles, setEspecesDisponibles] = useState([]);
  const { authFetch, permissions } = useAuth();
  const renderUser = (u) => (u?.full_name || u?.username || "—");

  // Fonction pour charger TOUS les dossiers
  const chargerTousLesDossiers = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await authFetch("http://127.0.0.1:8000/api/dossiers/");
      const data = await res.json();
      
      if (!res.ok) throw new Error(data.error || "Erreur lors de la récupération des dossiers");
      
      const list = Array.isArray(data) ? data : (data.results || []);
      setDossiers(list);
      setTousLesDossiers(list);
      
      if (list.length > 0) {
        const especes = [...new Set(list.map(d => d.espece).filter(Boolean))];
        setEspecesDisponibles(especes);
      }
      
    } catch (err) {
      setError(String(err));
      console.error("Erreur chargement dossiers:", err);
    } finally {
      setLoading(false);
    }
  }, [authFetch]);

  useEffect(() => {
    chargerTousLesDossiers();
  }, [chargerTousLesDossiers]);

  // Fonction pour appliquer les filtres
  const appliquerFiltres = useCallback((filtresActifs) => {
    if (!tousLesDossiers.length) return;
    
    let resultatsFiltres = [...tousLesDossiers];
    
    if (filtresActifs.recherche) {
      const terme = filtresActifs.recherche.toLowerCase();
      resultatsFiltres = resultatsFiltres.filter(dossier => {
        return (
          (dossier.nom && dossier.nom.toLowerCase().includes(terme)) ||
          (dossier.dossier_id && dossier.dossier_id.toLowerCase().includes(terme)) ||
          (dossier.proprietaire && dossier.proprietaire.toLowerCase().includes(terme)) ||
          (dossier.numero_telephone && dossier.numero_telephone.includes(terme)) ||
          (dossier.courriel && dossier.courriel.toLowerCase().includes(terme)) ||
          (dossier.espece && dossier.espece.toLowerCase().includes(terme))
        );
      });
    }
    
    if (filtresActifs.nom) {
      resultatsFiltres = resultatsFiltres.filter(dossier => 
        dossier.nom && dossier.nom.toLowerCase().includes(filtresActifs.nom.toLowerCase())
      );
    }
    
    if (filtresActifs.espece) {
      resultatsFiltres = resultatsFiltres.filter(dossier => 
        dossier.espece === filtresActifs.espece
      );
    }
    
    if (filtresActifs.sexe) {
      resultatsFiltres = resultatsFiltres.filter(dossier => 
        dossier.sexe === filtresActifs.sexe
      );
    }
    
    if (filtresActifs.dossier_id) {
      resultatsFiltres = resultatsFiltres.filter(dossier => 
        dossier.dossier_id && dossier.dossier_id.includes(filtresActifs.dossier_id)
      );
    }
    
    if (filtresActifs.proprietaire_nom) {
      resultatsFiltres = resultatsFiltres.filter(dossier => 
        dossier.proprietaire && dossier.proprietaire.toLowerCase().includes(filtresActifs.proprietaire_nom.toLowerCase())
      );
    }
    
    setDossiers(resultatsFiltres);
  }, [tousLesDossiers]);

  // Gérer le changement des filtres
  const handleFilterChange = (e) => {
    const { name, value } = e.target;
    const nouveauxFiltres = { ...filters, [name]: value };
    setFilters(nouveauxFiltres);
    
    if (name === 'recherche') {
      clearTimeout(window.rechercheTimer);
      window.rechercheTimer = setTimeout(() => {
        appliquerFiltres(nouveauxFiltres);
      }, 300);
    }
  };

  // Appliquer les filtres avancés immédiatement
  const handleFilterSelectChange = (e, filterName) => {
    const { value } = e.target;
    const nouveauxFiltres = { ...filters, [filterName]: value };
    setFilters(nouveauxFiltres);
    appliquerFiltres(nouveauxFiltres);
  };

  // Réinitialiser les filtres
  const handleReset = () => {
    setFilters({
      recherche: '',
      nom: '',
      espece: '',
      sexe: '',
      dossier_id: '',
      proprietaire_nom: ''
    });
    setDossiers(tousLesDossiers);
    setShowFilters(false); // Cache aussi les filtres
  };

  // Exporter en CSV
  const exporterCSV = () => {
    if (dossiers.length === 0) {
      alert("Aucun dossier à exporter");
      return;
    }
    
    const headers = ['ID', 'Nom', 'Espèce', 'Sexe', 'Âge', 'Propriétaire', 'Téléphone', 'Email'];
    const rows = dossiers.map(d => [
      d.dossier_id || d.id,
      d.nom,
      d.espece,
      d.sexe === 'MALE' ? 'Mâle' : d.sexe === 'FEMELLE' ? 'Femelle' : 'Inconnu',
      d.age || '?',
      d.proprietaire || 'N/A',
      d.numero_telephone || 'N/A',
      d.courriel || 'N/A'
    ]);
    
    const csvContent = [
      headers.join(','),
      ...rows.map(row => row.join(','))
    ].join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `dossiers_veterinaires_${new Date().toISOString().split('T')[0]}.csv`;
    link.click();
  };

  const sexeOptions = ['MALE', 'FEMELLE', 'INCONNU'];

  if (loading && dossiers.length === 0) return (
    <>
      <Header />
      <Container className="py-5 text-center">
        <Spinner animation="border" role="status">
          <span className="visually-hidden">Chargement...</span>
        </Spinner>
      </Container>
    </>
  );

  if (error) {
    return (
      <>
        <Header />
        <Container className="py-5">
          <Alert variant="danger">{error}</Alert>
        </Container>
      </>
    );
  }

  return (
    <>
      <Header />
      <Container className="py-4">
        {/* En-tête avec boutons */}
        <div className="d-flex justify-content-between align-items-center mb-4">
          <Button 
            variant="link" 
            onClick={() => navigate("/")}
            className="text-decoration-none"
          >
            <ChevronLeft size={20} /> Retour à l'accueil
          </Button>
          <div className="d-flex gap-2">
            <Button
              variant={showFilters ? "primary" : "outline-secondary"}
              onClick={() => setShowFilters(!showFilters)}
              className="d-flex align-items-center"
            >
              <Filter size={18} className="me-2" />
              {showFilters ? 'Masquer filtres' : 'Filtres avancés'}
            </Button>
            <Button
              variant="outline-primary"
              onClick={exporterCSV}
              disabled={dossiers.length === 0}
              className="d-flex align-items-center"
            >
              <Download size={18} className="me-2" />
              Exporter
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
        </div>

        {/* Carte titre */}
        <Card className="shadow-lg border-0 mb-4">
          <Card.Body className="d-flex flex-wrap align-items-center gap-3">
            <div className="d-flex align-items-center gap-3">
              <div className="icon-circle bg-primary-subtle">
                <Layers color="#0f766e" size={20} />
              </div>
              <div>
                <h2 className="mb-0 fw-bold">Recherche de dossiers</h2>
                <small className="text-muted">
                  {dossiers.length} dossier(s) trouvé(s) sur {tousLesDossiers.length} total
                  {filters.recherche && ` pour "${filters.recherche}"`}
                  {filters.espece && ` • Espèce: ${filters.espece}`}
                  {filters.sexe && ` • Sexe: ${filters.sexe === 'MALE' ? 'Mâle' : 'Femelle'}`}
                </small>
              </div>
            </div>
            <div className="ms-auto d-flex gap-2 flex-wrap">
              <Badge bg="light" text="dark" className="rounded-pill px-3 py-2">
                {dossiers.length}/{tousLesDossiers.length} dossiers
              </Badge>
            </div>
          </Card.Body>
        </Card>

        {/* Barre de recherche principale - AMÉLIORÉE */}
        <Card className="mb-4 shadow-sm border-0">
          <Card.Body className="p-4">
            <div className="mb-3">
              <label className="form-label fw-bold mb-2 d-flex align-items-center">
                <Search size={20} className="me-2" />
                Recherche rapide
              </label>
              <InputGroup size="lg">
                <Form.Control
                  type="text"
                  name="recherche"
                  value={filters.recherche}
                  onChange={handleFilterChange}
                  placeholder="Nom, ID, propriétaire, téléphone, email, espèce..."
                  className="border-end-0"
                />
                <Button 
                  variant="primary"
                  onClick={() => appliquerFiltres(filters)}
                  className="border-start-0"
                >
                  <Search size={20} />
                </Button>
              </InputGroup>
              <div className="form-text mt-2">
                Tapez pour rechercher automatiquement • 
                {filters.recherche && (
                  <Button 
                    variant="link" 
                    size="sm" 
                    className="p-0 ms-2"
                    onClick={() => {
                      setFilters({...filters, recherche: ''});
                      appliquerFiltres({...filters, recherche: ''});
                    }}
                  >
                    <X size={14} className="me-1" />
                    Effacer
                  </Button>
                )}
              </div>
            </div>

            {/* Filtres avancés - avec animation */}
            {showFilters && (
              <div className="mt-4 pt-4 border-top">
                <h5 className="mb-3 fw-bold">Filtres avancés</h5>
                
                <Row>
                  <Col md={6} lg={3}>
                    <Form.Group className="mb-3">
                      <Form.Label>Nom patient</Form.Label>
                      <Form.Control
                        type="text"
                        name="nom"
                        value={filters.nom}
                        onChange={handleFilterChange}
                        placeholder="Rex, Minou..."
                      />
                    </Form.Group>
                  </Col>
                  <Col md={6} lg={3}>
                    <Form.Group className="mb-3">
                      <Form.Label>ID Dossier</Form.Label>
                      <Form.Control
                        type="text"
                        name="dossier_id"
                        value={filters.dossier_id}
                        onChange={handleFilterChange}
                        placeholder="AN-000123"
                      />
                    </Form.Group>
                  </Col>
                  <Col md={6} lg={3}>
                    <Form.Group className="mb-3">
                      <Form.Label>Espèce</Form.Label>
                      <Form.Select
                        name="espece"
                        value={filters.espece}
                        onChange={(e) => handleFilterSelectChange(e, 'espece')}
                      >
                        <option value="">Toutes les espèces</option>
                        {especesDisponibles.map(espece => (
                          <option key={espece} value={espece}>
                            {espece}
                          </option>
                        ))}
                      </Form.Select>
                    </Form.Group>
                  </Col>
                  <Col md={6} lg={3}>
                    <Form.Group className="mb-3">
                      <Form.Label>Sexe</Form.Label>
                      <Form.Select
                        name="sexe"
                        value={filters.sexe}
                        onChange={(e) => handleFilterSelectChange(e, 'sexe')}
                      >
                        <option value="">Tous</option>
                        {sexeOptions.map(sexe => (
                          <option key={sexe} value={sexe}>
                            {sexe === 'MALE' ? '♂ Mâle' : sexe === 'FEMELLE' ? '♀ Femelle' : 'Inconnu'}
                          </option>
                        ))}
                      </Form.Select>
                    </Form.Group>
                  </Col>
                </Row>
                
                <Row>
                  <Col md={12}>
                    <Form.Group className="mb-4">
                      <Form.Label>Nom du propriétaire</Form.Label>
                      <Form.Control
                        type="text"
                        name="proprietaire_nom"
                        value={filters.proprietaire_nom}
                        onChange={handleFilterChange}
                        placeholder="Dupont, Martin..."
                      />
                    </Form.Group>
                  </Col>
                </Row>
                
                {/* Boutons des filtres - VISIBLES SEULEMENT QUAND FILTRES AFFICHÉS */}
                <div className="d-flex justify-content-end gap-2 pt-3 border-top">
                  <Button
                    variant="outline-danger"
                    onClick={handleReset}
                    className="d-flex align-items-center"
                  >
                    <X size={18} className="me-2" />
                    Tout réinitialiser
                  </Button>
                  <Button
                    variant="primary"
                    onClick={() => appliquerFiltres(filters)}
                    className="d-flex align-items-center"
                  >
                    <Filter size={18} className="me-2" />
                    Appliquer les filtres
                  </Button>
                </div>
              </div>
            )}
          </Card.Body>
        </Card>

        {/* Statistiques simplifiées - UNE SEULE CASE */}
        {dossiers.length > 0 && (
          <div className="mb-4">
            <Card className="border-0 shadow-sm bg-light">
              <Card.Body className="p-3">
                <div className="d-flex justify-content-between align-items-center">
                  <div>
                    <span className="fw-bold text-primary">{dossiers.length}</span>
                    <span className="text-muted ms-2">
                      dossier(s) trouvé(s) sur {tousLesDossiers.length} total
                    </span>
                  </div>
                  <div className="text-muted small">
                    {filters.espece && (
                      <Badge bg="info" className="me-2">
                        {filters.espece}: {dossiers.filter(d => d.espece === filters.espece).length}
                      </Badge>
                    )}
                    {filters.sexe && (
                      <Badge bg="warning" className="me-2">
                        {filters.sexe === 'MALE' ? '♂ Mâles' : '♀ Femelles'}: {dossiers.filter(d => d.sexe === filters.sexe).length}
                      </Badge>
                    )}
                  </div>
                </div>
              </Card.Body>
            </Card>
          </div>
        )}

        {/* Résultats */}
        {dossiers.length > 0 ? (
          <>
            <div className="d-flex justify-content-between align-items-center mb-3">
              <h5 className="mb-0">Résultats de la recherche</h5>
              <small className="text-muted">
                Affichage de {Math.min(dossiers.length, 12)} sur {dossiers.length} dossiers
              </small>
            </div>
            
            <Row className="g-3">
              {dossiers.slice(0, 12).map((d) => ( // Limite à 12 résultats pour meilleure perf
                <Col md={6} lg={4} key={d.id}>
                  <Card className="h-100 shadow-sm border-0 hover-shadow" style={{ 
                    borderRadius: "12px",
                    transition: "transform 0.2s, box-shadow 0.2s"
                  }}>
                    <Card.Body>
                      <div className="d-flex align-items-start justify-content-between mb-2">
                        <div>
                          <h5 className="card-title mb-0 d-flex align-items-center gap-2">
                            <span role="img" aria-label="paw">🐾</span>
                            {d.nom}
                          </h5>
                          <small className="text-muted">
                            {d.dossier_id ? `ID: ${d.dossier_id}` : `#${d.id}`}
                          </small>
                        </div>
                        <Badge 
                          bg={d.espece === 'Chien' ? 'primary' : d.espece === 'Chat' ? 'info' : 'secondary'}
                          className="px-3"
                        >
                          {d.espece}
                        </Badge>
                      </div>
                      
                      <div className="mb-2 text-muted small">
                        <div className="d-flex align-items-center gap-2 mb-1">
                          <span className="badge bg-light text-dark">
                            {d.age || "?"} ans
                          </span>
                          <span className="badge bg-light text-dark">
                            {d.sexe === "MALE" ? "♂ Mâle" : "♀ Femelle"}
                          </span>
                        </div>
                        
                        <div className="mt-2">
                          <div className="d-flex align-items-center gap-1">
                            <strong className="text-dark">Propriétaire:</strong>
                            <span>{d.proprietaire || "N/A"}</span>
                          </div>
                          
                          {d.numero_telephone && (
                            <div className="d-flex align-items-center gap-1 mt-1">
                              <span className="text-muted">📞</span>
                              <small>{d.numero_telephone}</small>
                            </div>
                          )}
                          
                          {d.courriel && (
                            <div className="d-flex align-items-center gap-1 mt-1">
                              <span className="text-muted">✉️</span>
                              <small>{d.courriel}</small>
                            </div>
                          )}
                        </div>
                      </div>
                      
                      <Button 
                        variant="outline-primary" 
                        size="sm"
                        onClick={() => navigate(`/dossier/${d.id}`)}
                        className="w-100 d-flex align-items-center justify-content-center gap-2 mt-3"
                      >
                        <Eye size={16} />
                        Voir le dossier complet
                      </Button>
                    </Card.Body>
                  </Card>
                </Col>
              ))}
            </Row>
            
            {/* Afficher un message si plus de 12 résultats */}
            {dossiers.length > 12 && (
              <Alert variant="info" className="mt-4 text-center">
                <span className="d-flex align-items-center justify-content-center gap-2">
                  <span>Plus de résultats disponibles ({dossiers.length - 12} supplémentaires)</span>
                  <Button 
                    variant="outline-info" 
                    size="sm"
                    onClick={() => {
                      // Pour afficher plus de résultats, tu pourrais ajouter une pagination
                      alert("Fonctionnalité de pagination à implémenter");
                    }}
                  >
                    Voir plus
                  </Button>
                </span>
              </Alert>
            )}
          </>
        ) : (
          <Alert variant="info" className="text-center py-5">
            <div className="py-4">
              <div className="mb-3">
                <Search size={48} className="text-muted" />
              </div>
              <h5 className="mb-3">Aucun dossier trouvé</h5>
              <p className="text-muted mb-4">
                {filters.recherche || filters.espece || filters.sexe 
                  ? "Aucun résultat ne correspond à vos critères de recherche."
                  : "Aucun dossier médical n'a été créé pour le moment."}
              </p>
              {!loading && permissions.canCreateDossier && (
                <Button 
                  variant="primary"
                  onClick={() => navigate("/creer")}
                  className="d-flex align-items-center gap-2 mx-auto"
                >
                  <Plus size={18} />
                  Créer le premier dossier
                </Button>
              )}
            </div>
          </Alert>
        )}
      </Container>
    </>
  );
}

export default AfficherDossiers;
