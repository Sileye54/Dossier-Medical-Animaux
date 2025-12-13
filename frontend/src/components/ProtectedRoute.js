import React from "react";
import { Navigate, useLocation } from "react-router-dom";
import { Spinner } from "react-bootstrap";
import { useAuth } from "../context/AuthContext";

function ProtectedRoute({ children, rolesAllowed = [] }) {
  const { isAuthenticated, loading, hasRole, mustChangePassword } = useAuth();
  const location = useLocation();
  const isOnPasswordPage = location.pathname === "/changer-mot-de-passe";

  if (loading) {
    return (
      <div className="d-flex justify-content-center align-items-center py-5">
        <Spinner animation="border" role="status">
          <span className="visually-hidden">Chargement...</span>
        </Spinner>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  if (mustChangePassword && !isOnPasswordPage) {
    return <Navigate to="/changer-mot-de-passe" replace />;
  }

  if (rolesAllowed.length > 0 && !rolesAllowed.some((role) => hasRole(role))) {
    return <Navigate to="/" replace />;
  }

  return children;
}

export default ProtectedRoute;
