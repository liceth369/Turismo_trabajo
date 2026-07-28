-- =============================================
-- Base de datos: turismo_choco
-- Compatible con phpMyAdmin / MySQL
-- =============================================

CREATE DATABASE IF NOT EXISTS `turismo_choco`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_general_ci;

USE `turismo_choco`;

-- -------------------------------------------
-- Tabla: usuarios
-- -------------------------------------------

DROP TABLE IF EXISTS `usuarios`;

CREATE TABLE `usuarios` (
  `id`              INT AUTO_INCREMENT PRIMARY KEY,
  `nombre`          VARCHAR(100)  NOT NULL,
  `apellido`        VARCHAR(100)  NOT NULL,
  `email`           VARCHAR(150)  NOT NULL UNIQUE,
  `password`        VARCHAR(255)  NOT NULL,
  `rol`             VARCHAR(20)   NOT NULL DEFAULT 'usuario',
  `telefono`        VARCHAR(50)   DEFAULT '',
  `bio`             TEXT          DEFAULT '',
  `fecha_registro`  DATETIME      DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -------------------------------------------
-- Tabla: destinos
-- -------------------------------------------

DROP TABLE IF EXISTS `destinos`;

CREATE TABLE `destinos` (
  `id`                INT AUTO_INCREMENT PRIMARY KEY,
  `nombre`            VARCHAR(150)  NOT NULL,
  `municipio`         VARCHAR(100)  NOT NULL,
  `categoria`         VARCHAR(80)   NOT NULL,
  `imagen_url`        VARCHAR(500)  DEFAULT '',
  `descripcion_corta` VARCHAR(300)  DEFAULT '',
  `descripcion`       TEXT          DEFAULT '',
  `mejor_epoca`       VARCHAR(200)  DEFAULT '',
  `actividades`       VARCHAR(300)  DEFAULT '',
  `accesos`           VARCHAR(200)  DEFAULT '',
  `activo`            TINYINT(1)    DEFAULT 1,
  `fecha_creacion`    DATETIME      DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
