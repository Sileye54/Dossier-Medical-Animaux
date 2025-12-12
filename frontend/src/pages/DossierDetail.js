import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Container, Row, Col, Card, Button, Badge, Spinner, Alert, Modal } from "react-bootstrap";
import { Edit2, Plus, ChevronLeft, Calendar, Users, Phone, Mail, Stethoscope, FileDown } from "lucide-react";
import Header from "../components/Header";
import "bootstrap/dist/css/bootstrap.min.css";
import { useAuth } from "../context/AuthContext";

function DossierDetail() {
    const { id } = useParams();
    const navigate = useNavigate();
    const { authFetch, permissions } = useAuth();
    const [dossier, setDossier] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [deleteLoading, setDeleteLoading] = useState(false);
    const [downloadLoading, setDownloadLoading] = useState(false);
    const [showConfirm, setShowConfirm] = useState(false);

    useEffect(() => {
        async function load() {
            setError(null);
            try {
                const res = await authFetch(`http://127.0.0.1:8000/api/dossier/${id}/`);
                const data = await res.json();
                if (!res.ok) throw new Error(data.error || "Erreur lors de la récupération du dossier");
                setDossier(data.dossier);
            } catch (err) {
                setError(String(err));
            } finally {
                setLoading(false);
            }
        }
        load();
    }, [authFetch, id]);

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

    if (!dossier) return (
        <>
            <Header />
            <Container className="py-5">
                <Alert variant="warning">Dossier introuvable.</Alert>
            </Container>
        </>
    );

    const confirmDelete = async () => {
        setDeleteLoading(true);
        setError(null);
        try {
            const res = await authFetch(`http://127.0.0.1:8000/api/patients/${dossier.id}/`, {
                method: "DELETE",
            });
            if (!res.ok) {
                const data = await res.json().catch(() => ({}));
                throw new Error(data.detail || data.error || "Impossible de supprimer le dossier");
            }
            navigate("/afficher");
        } catch (err) {
            setError(String(err.message || err));
        } finally {
            setDeleteLoading(false);
            setShowConfirm(false);
        }
    };

    const renderUser = (userObj) => (userObj?.full_name || userObj?.username || "—");
    const handleDownloadPdf = async () => {
        if (!dossier?.id) return;
        setDownloadLoading(true);
        setError(null);
        try {
            const res = await authFetch(`http://127.0.0.1:8000/api/patients/${dossier.id}/pdf/`, {
                method: "GET",
            });
            if (!res.ok) {
                const data = await res.json().catch(() => ({}));
                throw new Error(data.error || data.detail || "Impossible de générer le PDF");
            }
            const blob = await res.blob();
            const url = window.URL.createObjectURL(blob);
            const link = document.createElement("a");
            link.href = url;
            link.download = dossier.dossier_id ? `${dossier.dossier_id}.pdf` : `dossier_${dossier.id}.pdf`;
            document.body.appendChild(link);
            link.click();
            link.remove();
            window.URL.revokeObjectURL(url);
        } catch (err) {
            setError(String(err.message || err));
        } finally {
            setDownloadLoading(false);
        }
    };

    return (
        <>
            <Header />
            <Container className="py-4">
                <Button 
                    variant="link" 
                    onClick={() => navigate("/consulter")}
                    className="mb-3 text-decoration-none"
                >
                    <ChevronLeft size={20} /> Retour à la recherche
                </Button>

                {/* Header Card */}
                <Card className="mb-4 shadow-lg border-0" style={{ background: "linear-gradient(135deg, #14b8a6 0%, #0ea5e9 100%)", color: "white" }}>
                    <Card.Body className="p-4">
                        <Row>
                            <Col md={8}>
                                <h2 className="mb-2" style={{ fontSize: "2rem", fontWeight: "800" }}>
                                    🐾 {dossier.nom}
                                </h2>
                                <div className="d-flex align-items-center gap-2">
                                    <small className="opacity-75">
                                        Créé par {renderUser(dossier.cree_par)}
                                    </small>
                                </div>
                            </Col>
                            <Col md={4} className="text-end d-flex gap-2 justify-content-end align-items-start">
                                <Button 
                                    variant="outline-light" 
                                    size="sm"
                                    onClick={handleDownloadPdf}
                                    disabled={downloadLoading}
                                    className="fw-bold"
                                >
                                    <FileDown size={18} className="me-1" />
                                    {downloadLoading ? "Export..." : "PDF"}
                                </Button>
                                {permissions.canAddConsultation && (
                                    <Button 
                                        variant="light" 
                                        size="sm"
                                        onClick={() => navigate(`/ajouter/${dossier.id}`)}
                                        className="fw-bold"
                                    >
                                        <Plus size={18} className="me-1" />
                                        Consultation
                                    </Button>
                                )}
                                {permissions.canEditDossier && (
                                    <Button 
                                        variant="outline-light" 
                                        size="sm"
                                        onClick={() => navigate(`/modifier/${dossier.id}`)}
                                        className="fw-bold"
                                    >
                                        <Edit2 size={18} className="me-1" />
                                        Modifier
                                    </Button>
                                )}
                                {permissions.canDeleteDossier && (
                                    <Button 
                                        variant="danger" 
                                        size="sm"
                                        onClick={() => setShowConfirm(true)}
                                        disabled={deleteLoading}
                                        className="fw-bold"
                                    >
                                        {deleteLoading ? "Suppression..." : "Supprimer"}
                                    </Button>
                                )}
                            </Col>
                        </Row>
                    </Card.Body>
                </Card>

                {/* Proprietaire Info */}
                <Row className="mb-4">
                    <Col md={6}>
                        <Card className="h-100 shadow-sm border-0">
                            <Card.Header style={{ background: "#f3f4f6", borderBottom: "2px solid #e5e7eb" }} className="border-0">
                                <Card.Title className="mb-0 d-flex align-items-center gap-2">
                                    <Users size={20} color="#2563eb" />
                                    <span style={{ fontWeight: "700", color: "#1f2937" }}>Propriétaire</span>
                                </Card.Title>
                            </Card.Header>
                            <Card.Body>
                                <p className="mb-2"><strong style={{ color: "#2563eb" }}>{dossier.proprietaire}</strong></p>
                                <p className="mb-1 d-flex align-items-center gap-2">
                                    <Phone size={16} color="#666" />
                                    {dossier.numero_telephone || "N/A"}
                                </p>
                                <p className="mb-0 d-flex align-items-center gap-2">
                                    <Mail size={16} color="#666" />
                                    {dossier.courriel || "N/A"}
                                </p>
                            </Card.Body>
                        </Card>
                    </Col>

                    <Col md={6}>
                        <Card className="h-100 shadow-sm border-0">
                            <Card.Header style={{ background: "#f3f4f6", borderBottom: "2px solid #e5e7eb" }} className="border-0">
                                <Card.Title className="mb-0 d-flex align-items-center gap-2">
                                    <Stethoscope size={20} color="#10b981" />
                                    <span style={{ fontWeight: "700", color: "#1f2937" }}>Informations de l'animal</span>
                                </Card.Title>
                            </Card.Header>
                            <Card.Body>
                                <Row>
                                    <Col xs={6}>
                                        <small style={{ color: "#6b7280" }}>Nom</small>
                                        <p className="mb-0 fw-bold">{dossier.nom}</p>
                                    </Col>
                                    <Col xs={6}>
                                        <small style={{ color: "#6b7280" }}>Espèce</small>
                                        <p className="mb-0 fw-bold">{dossier.espece}</p>
                                    </Col>
                                    <Col xs={6}>
                                        <small style={{ color: "#6b7280" }}>Âge</small>
                                        <p className="mb-0 fw-bold">{dossier.age || "?"} ans</p>
                                    </Col>
                                    <Col xs={6}>
                                        <small style={{ color: "#6b7280" }}>Sexe</small>
                                        <p className="mb-0 fw-bold">{dossier.sexe}</p>
                                    </Col>
                                </Row>
                            </Card.Body>
                        </Card>
                    </Col>
                </Row>

                {/* Consultations */}
                <div>
                    <h4 className="mb-3 fw-bold d-flex align-items-center gap-2">
                        <Calendar size={24} color="#2563eb" />
                        Consultations ({dossier.consultations?.length || 0})
                    </h4>
                    
                    {dossier.consultations && dossier.consultations.length > 0 ? (
                        <div className="d-flex flex-column gap-3">
                            {dossier.consultations.map((c) => (
                                <Card key={c.id} className="shadow-sm border-0">
                                    <Card.Body>
                                        <Row>
                                            <Col md={8}>
                                                <div className="mb-2">
                                                    <Badge bg="info" className="me-2">
                                                        Date: {c.date}
                                                    </Badge>
                                                    <small className="text-muted">
                                                        Créé par {renderUser(c.cree_par)}
                                                    </small>
                                                </div>

                                                {(c.motif || c.note) && (
                                                    <div className="mb-2">
                                                        <strong style={{ color: "#1f2937" }}>Motif:</strong>
                                                        <p className="mb-0" style={{ color: "#6b7280" }}>
                                                            {c.motif || c.note}
                                                        </p>
                                                    </div>
                                                )}

                                                {c.diagnostic && (
                                                    <div className="mb-2">
                                                        <strong style={{ color: "#1f2937" }}>Diagnostic:</strong>
                                                        <p className="mb-0" style={{ color: "#6b7280" }}>
                                                            {c.diagnostic}
                                                        </p>
                                                    </div>
                                                )}

                                                {c.prescriptions && c.prescriptions.length > 0 && (
                                                    <div>
                                                        <strong style={{ color: "#1f2937" }} className="d-block mb-2">
                                                            Prescriptions
                                                        </strong>
                                                        <div className="ps-3">
                                                            {c.prescriptions.map((p) => (
                                                                <Card key={p.id} style={{ background: "#f9fafb", border: "1px solid #e5e7eb" }} className="mb-2">
                                                                    <Card.Body className="p-3">
                                                                        <div><strong>{p.medicament}</strong></div>
                                                                        {p.posologie && <small style={{ color: "#6b7280" }}>Posologie: {p.posologie}</small>}
                                                                        {p.duree && <small style={{ color: "#6b7280" }} className="d-block">Durée: {p.duree}</small>}
                                                                        {p.notes && <small style={{ color: "#6b7280" }} className="d-block">Notes: {p.notes}</small>}
                                                                    </Card.Body>
                                                                </Card>
                                                            ))}
                                                        </div>
                                                    </div>
                                                )}
                                            </Col>
                                        </Row>
                                    </Card.Body>
                                </Card>
                            ))}
                        </div>
                    ) : (
                        <Alert variant="light" className="text-center py-5">
                            <p className="mb-0" style={{ color: "#6b7280", fontSize: "1.1rem" }}>
                                Aucune consultation enregistrée
                            </p>
                            {permissions.canAddConsultation && (
                                <Button 
                                    variant="primary" 
                                    size="sm"
                                    onClick={() => navigate(`/ajouter/${dossier.id}`)}
                                    className="mt-2"
                                >
                                    Ajouter une consultation
                                </Button>
                            )}
                        </Alert>
                    )}
                </div>
            </Container>

            <Modal show={showConfirm} onHide={() => setShowConfirm(false)} centered>
                <Modal.Header closeButton>
                    <Modal.Title>Confirmer la suppression</Modal.Title>
                </Modal.Header>
                <Modal.Body>
                    <p>Supprimer ce dossier supprimera aussi ses consultations et prescriptions. Cette action est définitive.</p>
                </Modal.Body>
                <Modal.Footer>
                    <Button variant="secondary" onClick={() => setShowConfirm(false)}>
                        Annuler
                    </Button>
                    <Button variant="danger" onClick={confirmDelete} disabled={deleteLoading}>
                        {deleteLoading ? "Suppression..." : "Confirmer la suppression"}
                    </Button>
                </Modal.Footer>
            </Modal>
        </>
    );
}

export default DossierDetail;
