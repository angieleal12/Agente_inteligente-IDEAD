import { Navigate } from 'react-router-dom';
import { obtenerToken } from '../../../api/adminService';

export function RutaProtegida({ children }) {
  const token = obtenerToken();

  if (!token) {
    return <Navigate to="/admin/login" replace />;
  }

  return children;
}