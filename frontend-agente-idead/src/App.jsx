import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ChatPage } from './features/chat/ChatPage';
import { LoginPage } from './features/admin/LoginPage';
import { RecuperarPasswordPage } from './features/admin/RecuperarPasswordPage';
import { AdminPage } from './features/admin/AdminPage';
import { RutaProtegida } from './features/admin/components/RutaProtegida';
import { ThemeProvider } from './features/shared/ThemeProvider';

export default function App() {
  return (
    <ThemeProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<ChatPage />} />
          <Route path="/admin/login" element={<LoginPage />} />
          <Route
            path="/admin/recuperar-password"
            element={<RecuperarPasswordPage />}
          />
          <Route
            path="/admin"
            element={
              <RutaProtegida>
                <AdminPage />
              </RutaProtegida>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </ThemeProvider>
  );
}