import React from "react";
import { Navbar, Nav, Container, Button } from "react-bootstrap";
import { useNavigate, useLocation } from "react-router-dom";
import { LogOut, PawPrint } from "lucide-react";
import "bootstrap/dist/css/bootstrap.min.css";
import { useAuth } from "../context/AuthContext";

function Header() {
  const navigate = useNavigate();
  const { pathname } = useLocation();
  const { permissions, logout, user } = useAuth();
  const isActive = (path) => pathname === path;

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <>
      <Navbar expand="lg" sticky="top" className="shadow-sm header-glass" variant="dark">
        <Container>
          <Navbar.Brand onClick={() => navigate("/")} className="d-flex align-items-center gap-2 brand-link">
            <span className="brand-icon d-inline-flex align-items-center justify-content-center">
              <PawPrint size={20} />
            </span>
            <div className="fw-bold">Dosmedan</div>
          </Navbar.Brand>

          <Navbar.Toggle aria-controls="basic-navbar-nav" />
          <Navbar.Collapse id="basic-navbar-nav">
            <Nav className="me-auto gap-2 align-items-center">
              <Nav.Link
                onClick={() => navigate("/")}
                className={`nav-pill ${isActive("/") ? "active" : ""}`}
              >
                Accueil
              </Nav.Link>
              {permissions.canCreateDossier && (
                <Nav.Link
                  onClick={() => navigate("/creer")}
                  className={`nav-pill ${isActive("/creer") ? "active" : ""}`}
                >
                  Créer un dossier
                </Nav.Link>
              )}
              {permissions.canConsult && (
                <Nav.Link
                  onClick={() => navigate("/consulter")}
                  className={`nav-pill ${isActive("/consulter") ? "active" : ""}`}
                >
                  Consulter un dossier
                </Nav.Link>
              )}
              {permissions.canConsult && (
                <Nav.Link
                  onClick={() => navigate("/afficher")}
                  className={`nav-pill ${isActive("/afficher") ? "active" : ""}`}
                >
                  Tous les dossiers
                </Nav.Link>
              )}
              {permissions.canManageUsers && (
                <Nav.Link
                  onClick={() => navigate("/admin-utilisateurs")}
                  className={`nav-pill ${isActive("/admin-utilisateurs") ? "active" : ""}`}
                >
                  Admin utilisateurs
                </Nav.Link>
              )}
            </Nav>

            <Nav className="ms-auto align-items-center gap-2">
              {user?.username && (
                <span className="text-white-50 small me-2">
                  {user.username}
                </span>
              )}
              <Button
                variant="outline-light"
                size="sm"
                className="d-flex align-items-center gap-2"
                onClick={handleLogout}
              >
                <LogOut size={16} />
                Déconnexion
              </Button>
            </Nav>
          </Navbar.Collapse>
        </Container>
      </Navbar>

      <style>{`
        .header-glass {
          background: linear-gradient(120deg, #0f172a 0%, #14b8a6 55%, #7dd3fc 100%);
          backdrop-filter: blur(10px);
          border-bottom: 1px solid rgba(255, 255, 255, 0.06);
          z-index: 1020;
        }
        .brand-link { color: #ffffff !important; cursor: pointer; }
        .brand-icon {
          width: 32px;
          height: 32px;
          border-radius: 10px;
          background: rgba(255, 255, 255, 0.1);
        }
        .nav-pill {
          color: rgba(255,255,255,0.8) !important;
          border-radius: 999px;
          padding: 0.35rem 0.9rem;
          transition: background 0.18s ease, color 0.18s ease;
        }
        .nav-pill:hover {
          color: #ffffff !important;
          background: rgba(255, 255, 255, 0.12);
        }
        .nav-pill.active {
          color: #0f172a !important;
          background: #ffffff;
          font-weight: 700;
        }
      `}</style>
    </>
  );
}

export default Header;
