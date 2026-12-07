-- Activamos la extensión vectorial para futuras búsquedas semánticas
CREATE EXTENSION IF NOT EXISTS vector;

-- 1. Base de conocimiento principal
CREATE TABLE IF NOT EXISTS intenciones (
    id SERIAL PRIMARY KEY,
    tag VARCHAR(100) UNIQUE NOT NULL,
    tema VARCHAR(50),
    respuesta TEXT NOT NULL,
    embedding VECTOR(384),
    activo BOOLEAN DEFAULT TRUE,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Frases o patrones asociados a cada intención
CREATE TABLE IF NOT EXISTS patrones (
    id SERIAL PRIMARY KEY,
    intencion_id INT NOT NULL REFERENCES intenciones(id) ON DELETE CASCADE,
    texto TEXT NOT NULL
);

-- 3. Cola de aprendizaje (Human-in-the-Loop) para preguntas no entendidas
CREATE TABLE IF NOT EXISTS consultas_pendientes (
    id SERIAL PRIMARY KEY,
    sesion_id VARCHAR(100),
    pregunta_docente TEXT NOT NULL,
    estado VARCHAR(30) DEFAULT 'pendiente', -- pendiente, aprobada, descartada
    respuesta_sugerida TEXT,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Configuración de soporte humano UPMT
CREATE TABLE IF NOT EXISTS soporte_config (
    id SERIAL PRIMARY KEY,
    dependencia VARCHAR(150) NOT NULL,
    mensaje_escalamiento TEXT NOT NULL,
    correo VARCHAR(120) NOT NULL,
    whatsapp VARCHAR(30) NOT NULL,
    horario VARCHAR(150) NOT NULL
);

-- Insertamos los canales reales de la UPMT
INSERT INTO soporte_config (dependencia, mensaje_escalamiento, correo, whatsapp, horario)
VALUES (
    'Unidad de Pedagogía y Mediaciones Tecnológicas (UPMT) - IDEAD',
    'De momento tu pregunta no la puedo responder, comunícate con el personal de la UPMT en los siguientes canales:',
    'virtual@ut.edu.co',
    '3216475364',
    'Lunes a viernes de 8:00 a.m. a 12:00 m. y de 2:00 p.m. a 6:00 p.m.'
);
-- Tabla que almacena las cuentas del equipo administrativo con acceso al panel
CREATE TABLE IF NOT EXISTS usuarios_admin (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    correo VARCHAR(150) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    activo BOOLEAN DEFAULT TRUE,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- Tabla para gestionar los enlaces temporales de recuperación de contraseña
CREATE TABLE IF NOT EXISTS tokens_recuperacion (
    id SERIAL PRIMARY KEY,
    usuario_id INTEGER NOT NULL REFERENCES usuarios_admin(id) ON DELETE CASCADE,
    token_hash TEXT NOT NULL,
    expira_en TIMESTAMP NOT NULL,
    usado BOOLEAN DEFAULT FALSE,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- Taqbla para registrar los intentos de inicio de sesión fallidos y prevenir ataques de fuerza bruta
CREATE TABLE IF NOT EXISTS tokens_recuperacion (
    id SERIAL PRIMARY KEY,
    usuario_id INTEGER NOT NULL REFERENCES usuarios_admin(id) ON DELETE CASCADE,
    token_hash VARCHAR(64) NOT NULL UNIQUE,
    expira_en TIMESTAMPTZ NOT NULL,
    usado BOOLEAN NOT NULL DEFAULT FALSE,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_tokens_recuperacion_hash
    ON tokens_recuperacion (token_hash);