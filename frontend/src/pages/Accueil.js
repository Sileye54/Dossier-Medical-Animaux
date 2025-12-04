import React from "react";
import { Container, Row, Col, Card, Badge, Button } from "react-bootstrap";
import { useNavigate } from "react-router-dom";
import { Plus, FileText, Eye, Stethoscope, ShieldCheck, PhoneCall, ClipboardList } from "lucide-react";
import Header from "../components/Header";
import "bootstrap/dist/css/bootstrap.min.css";
import { useAuth } from "../context/AuthContext";

function Accueil() {
  const navigate = useNavigate();
  const { user, roleDetails, permissions } = useAuth();
  const actions = [
    permissions.canCreateDossier && {
      icon: <Plus size={22} />,
      title: "Créer un dossier",
      text: "Ajouter un nouveau patient et préparer sa première visite.",
      onClick: () => navigate("/creer"),
      accent: "linear-gradient(135deg, #22d3ee, #34d399)",
    },
    permissions.canConsult && {
      icon: <Eye size={22} />,
      title: "Consulter un dossier",
      text: "Recherche instantanée par ID, animal ou propriétaire pour accéder à l’historique.",
      onClick: () => navigate("/consulter"),
      accent: "linear-gradient(135deg, #38bdf8, #14b8a6)",
    },
    permissions.canConsult && {
      icon: <FileText size={22} />,
      title: "Tous les dossiers",
      text: "Vue d’ensemble des patients pour suivre l’activité de la clinique.",
      onClick: () => navigate("/afficher"),
      accent: "linear-gradient(135deg, #14b8a6, #7dd3fc)",
    },
    permissions.canManageUsers && {
      icon: <ShieldCheck size={22} />,
      title: "Gérer les utilisateurs",
      text: "Créer ou ajuster les comptes et rôles de la clinique.",
      onClick: () => navigate("/admin-utilisateurs"),
      accent: "linear-gradient(135deg, #13b491ff, #0ea5e9)",
    },
  ].filter(Boolean);

  const services = [
    { icon: <Stethoscope size={20} />, title: "Consultations", text: "Historique, diagnostics et prescriptions regroupés.", action: () => navigate("/consulter") },
    { icon: <ClipboardList size={20} />, title: "Dossiers complets", text: "Identité, contacts, visites et fichiers centralisés.", action: () => navigate("/afficher") },
    { icon: <ShieldCheck size={20} />, title: "Sécurisé", text: "Accès maîtrisé pour toute l’équipe de soins.", action: () => navigate("/login") },
    { icon: <PhoneCall size={20} />, title: "Contact rapide", text: "Joindre les propriétaires en un clic.", action: () => navigate("/consulter") },
  ];

  return (
    <>
      <Header />

      <section className="accueil-hero">
        <Container>
          <Row className="align-items-center g-4">
            <Col lg={7}>
              <h1 className="display-5 fw-bold text-white mt-3 mb-3">
                Organisez vos dossiers animaux en toute sérénité.
              </h1>
              <p className="text-white-50 mb-2">Connecté en tant que {user?.username || "membre"}</p>
              <div className="d-flex flex-wrap gap-2 mb-3">
                {(roleDetails && roleDetails.length > 0 ? roleDetails : [{ code: "ASSISTANT", nom: "Rôle par défaut" }]).map((role) => (
                  <Badge key={role.code || role.nom} bg="light" text="dark" className="rounded-pill">
                    {role.nom || role.code}
                  </Badge>
                ))}
              </div>
            </Col>
          </Row>

          {actions.length > 0 ? (
            <Row className="g-3">
              {actions.map((card) => (
                <Col md={4} sm={6} key={card.title}>
                  <Card
                    className="h-100 action-tile text-white"
                    onClick={card.onClick}
                    role="button"
                    style={{ background: card.accent }}
                  >
                    <Card.Body className="p-4">
                      <div className="icon-circle bg-white text-dark mb-3" style={{ width: 42, height: 42 }}>
                        {card.icon}
                      </div>
                      <h5 className="fw-bold mb-1">{card.title}</h5>
                      <p className="mb-0 text-white-50">{card.text}</p>
                      <Button variant="outline-light" size="sm" className="mt-3 me-2" onClick={card.onClick}>
                        Accéder
                      </Button>
                      {card.title === "Consulter un dossier" && permissions.canAddConsultation && (
                        <Button variant="light" size="sm" className="mt-3" onClick={() => navigate("/consulter")}>
                          Ajouter une consultation
                        </Button>
                      )}
                    </Card.Body>
                  </Card>
                </Col>
              ))}
            </Row>
          ) : (
            <Card className="mt-3 shadow border-0">
              <Card.Body className="p-4">
                <h6 className="fw-bold mb-2">Aucune action disponible</h6>
                <p className="mb-0 text-muted">
                  Votre rôle actuel ne dispose pas encore d'actions associées. Contactez un administrateur pour obtenir des accès.
                </p>
              </Card.Body>
            </Card>
          )}
        </Container>
      </section>

      <section className="accueil-section">
        <Container>
          <div className="d-flex align-items-center gap-3 mb-4">
            <div className="accent-line" />
            <div>
              <p className="text-uppercase text-muted fw-bold mb-1">Services</p>
              <h3 className="section-title mb-0">Ce que nous offrons</h3>
            </div>
          </div>

          <Row className="g-4">
            {services.map((service) => (
              <Col md={3} sm={6} key={service.title}>
                <Card className="shadow-sm border-0 h-100 soft-card">
                  <Card.Body className="p-4 d-flex flex-column">
                    <div className="icon-circle bg-info-subtle mb-3">
                      {service.icon}
                    </div>
                    <h6 className="fw-bold mb-2">{service.title}</h6>
                    <p className="text-muted mb-3 flex-grow-1">{service.text}</p>
                  </Card.Body>
                </Card>
              </Col>
            ))}
          </Row>
        </Container>
      </section>

      <footer className="accueil-footer">
        <Container className="d-flex flex-column flex-md-row align-items-center justify-content-between">
          <div>
            <div className="fw-bold text-dark">Dosmedan</div>
            <small className="text-muted">Gestion moderne des dossiers médicaux vétérinaires.</small>
          </div>
          <div className="d-flex align-items-center gap-3">
          </div>
        </Container>
      </footer>

      <style>{`
        .accueil-hero {
          background: radial-gradient(120% 120% at 15% 15%, rgba(20, 184, 166, 0.18), transparent),
                      radial-gradient(120% 120% at 85% 10%, rgba(125, 211, 252, 0.2), transparent),
                      linear-gradient(135deg, #0f172a 0%, #14b8a6 45%, #7dd3fc 100%);
          color: white;
          padding: 3.5rem 0 4rem;
        }
        .accueil-hero p,
        .accueil-hero .text-muted,
        .accueil-hero .text-white-50 {
          color: #f8fafc !important;
        }
        .accueil-section {
          padding: 3rem 0;
          background: #f8fafc;
        }
        .hero-badge {
          border: 1px solid rgba(255,255,255,0.2);
          background: rgba(255,255,255,0.08) !important;
        }
        .icon-circle {
          width: 44px;
          height: 44px;
          border-radius: 12px;
          display: inline-flex;
          align-items: center;
          justify-content: center;
        }
        .soft-card {
          background: white;
          border: 1px solid #e7eef9;
          border-radius: 14px;
        }
        .action-tile {
          transition: transform 0.18s ease, box-shadow 0.18s ease;
          border-radius: 14px;
        }
        .action-tile:hover {
          transform: translateY(-4px);
          box-shadow: 0 12px 28px rgba(15, 23, 42, 0.12);
        }
        .section-title {
          font-weight: 800;
          color: #0f172a;
        }
        .accent-line {
          width: 48px;
          height: 4px;
          border-radius: 999px;
          background: linear-gradient(90deg, #22d3ee, #34d399);
        }
        .accueil-footer {
          background: #ffffff;
          border-top: 1px solid #e5e7eb;
          padding: 1.5rem 0;
        }
      `}</style>
    </>
  );
}

export default Accueil;
