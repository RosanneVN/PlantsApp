import { useState, useRef, useEffect, useMemo } from "react";
import {
  Button,
  Input,
  Modal,
  Card,
  Title,
  Loading,
  Select,
} from "animal-island-ui";
import { usePlants, useCreatePlant, useDeletePlant } from "../hooks/usePlants";
import { useCountries, useCities } from "../hooks/useWeather";
import type { Plant } from "../types";

interface PlantListProps {
  onSelectPlant: (plant: Plant) => void;
}

function getHealthClass(pct: number | null): string {
  if (pct === null) return "warning";
  if (pct >= 80) return "healthy";
  if (pct >= 40) return "warning";
  return "critical";
}

function HealthBar({ pct }: { pct: number | null }) {
  const cls = getHealthClass(pct);
  const value = pct ?? 0;
  return (
    <div className="health-bar-container">
      <div className="health-bar-track">
        <div
          className={`health-bar-fill ${cls}`}
          style={{ width: `${value}%` }}
        />
      </div>
      <span className={`health-bar-label ${cls}`}>
        {pct != null ? `${pct}%` : "?"}
      </span>
    </div>
  );
}

export default function PlantList({ onSelectPlant }: PlantListProps) {
  const { data: plants, isLoading, isError } = usePlants();
  const createPlant = useCreatePlant();
  const deletePlant = useDeletePlant();

  const [modalOpen, setModalOpen] = useState(false);
  const [confirmDeleteId, setConfirmDeleteId] = useState<number | null>(null);
  const [name, setName] = useState("");
  const [species, setSpecies] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [dragging, setDragging] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [selectedCountry, setSelectedCountry] = useState<string | null>(null);
  const [selectedCity, setSelectedCity] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const { data: countries = [], isLoading: loadingCountries } =
    useCountries(modalOpen);
  const { data: cities = [], isLoading: loadingCities } = useCities(
    selectedCountry ?? "",
    modalOpen,
  );

  const previewUrl = useMemo(() => {
    if (!file) return null;
    return URL.createObjectURL(file);
  }, [file]);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const handleFileChange = (f: File | null) => {
    if (f) setFile(f);
  };

  const openModal = () => {
    setName("");
    setSpecies("");
    setFile(null);
    setErrorMsg("");
    setSelectedCountry(null);
    setSelectedCity(null);
    setModalOpen(true);
  };

  const handleCreate = async () => {
    if (!file) {
      setErrorMsg("Por favor selecciona una foto de la planta 🌿");
      return;
    }
    setErrorMsg("");
    const formData = new FormData();
    formData.append("name", name.trim());
    formData.append("species", species.trim());
    formData.append("file", file);
    if (selectedCity) {
      formData.append("city", selectedCity);
    }
    try {
      await createPlant.mutateAsync(formData);
      setModalOpen(false);
    } catch (e: unknown) {
      setErrorMsg(e instanceof Error ? e.message : "Error inesperado");
    }
  };

  const handleConfirmDelete = async () => {
    if (confirmDeleteId === null) return;
    await deletePlant.mutateAsync(confirmDeleteId);
    setConfirmDeleteId(null);
  };

  if (isLoading)
    return (
      <div className="loading-overlay">
        <div className="spinner" />
        <div className="loading-text">Cargando tus plantas...</div>
      </div>
    );

  if (isError)
    return (
      <div className="empty-state fade-in">
        <div className="empty-state-emoji">😵</div>
        <div className="empty-state-title">Error de conexión</div>
        <div className="empty-state-desc">
          No se pudo conectar con el servidor. ¿Está el backend corriendo?
        </div>
      </div>
    );

  const plantList = plants ?? [];

  return (
    <div className="fade-in">
      <div className="section-header">
        <Title size="large" color="app-teal">
          Mis Plantas 🌿
        </Title>
        <Button type="primary" onClick={openModal}>
          + Nueva Planta
        </Button>
      </div>

      {plantList.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-emoji">🪴</div>
          <div className="empty-state-title">¡Tu jardín está vacío!</div>
          <div className="empty-state-desc">
            Añade tu primera planta y deja que la IA analice su salud.
          </div>
          <Button type="primary" size="large" onClick={openModal}>
            Añadir mi primera planta 🌱
          </Button>
        </div>
      ) : (
        <div className="plant-grid">
          {plantList.map((plant) => {
            const latestPhoto = plant.photos?.[plant.photos.length - 1];
            const healthCls = getHealthClass(plant.health_percentage);
            return (
              <div
                key={plant.id}
                className="plant-card"
                onClick={() => onSelectPlant(plant)}
              >
                <Card
                  style={{ padding: 0, overflow: "hidden", cursor: "pointer" }}
                >
                  {latestPhoto ? (
                    <img
                      src={`/${latestPhoto.image_path}`}
                      alt={plant.name}
                      className="plant-card-image"
                      onError={(e) => {
                        (e.target as HTMLImageElement).style.display = "none";
                      }}
                    />
                  ) : (
                    <div className="plant-card-image-placeholder">🌿</div>
                  )}
                  <div className="plant-card-body">
                    <div className="plant-card-name">
                      {plant.name || "Planta sin nombre"}
                    </div>
                    <div className="plant-card-species">
                      {plant.species || "Especie desconocida"}
                    </div>
                    <HealthBar pct={plant.health_percentage} />
                    {latestPhoto && (
                      <div style={{ marginTop: 10 }}>
                        <span className={`health-status-badge ${healthCls}`}>
                          {healthCls === "healthy"
                            ? "✅"
                            : healthCls === "warning"
                              ? "⚠️"
                              : "🚨"}{" "}
                          {latestPhoto.health_status}
                        </span>
                      </div>
                    )}
                    <div
                      style={{
                        marginTop: 12,
                        display: "flex",
                        justifyContent: "flex-end",
                      }}
                    >
                      <Button
                        type="primary"
                        size="small"
                        danger
                        onClick={(e) => {
                          e.stopPropagation();
                          setConfirmDeleteId(plant.id);
                        }}
                      >
                        🗑 Eliminar
                      </Button>
                    </div>
                  </div>
                </Card>
              </div>
            );
          })}

          {/* Tarjeta de añadir planta */}
          <div className="add-plant-card" onClick={openModal}>
            <div className="add-plant-icon">🌱</div>
            <div className="add-plant-text">Añadir nueva planta</div>
          </div>
        </div>
      )}

      {/* Modal: Crear planta */}
      <Modal
        open={modalOpen}
        title="🌱 Nueva Planta"
        typewriter={false}
        onClose={() => setModalOpen(false)}
        onOk={handleCreate}
        footer={
          <>
            <Button onClick={() => setModalOpen(false)}>Cancelar</Button>
            <Button
              type="primary"
              loading={createPlant.isPending}
              onClick={handleCreate}
            >
              {createPlant.isPending ? "Analizando..." : "✨ Añadir y Analizar"}
            </Button>
          </>
        }
      >
        <div className="form-group">
          <label className="form-label">Nombre (opcional)</label>
          <Input
            placeholder="Ej: Mi Monstera 🌿"
            value={name}
            onChange={(e) => setName(e.target.value)}
            allowClear
          />
        </div>
        <div className="form-group">
          <label className="form-label">Especie (opcional)</label>
          <Input
            placeholder="La IA la identificará automáticamente"
            value={species}
            onChange={(e) => setSpecies(e.target.value)}
            allowClear
          />
        </div>
        <div className="form-group">
          <label className="form-label">📍 Ubicación (opcional)</label>
          <div style={{ marginBottom: 8 }}>
            <Select
              value={selectedCountry ?? ""}
              options={countries.map((c) => ({ key: c, label: c }))}
              onChange={(val) => {
                setSelectedCountry(val);
                setSelectedCity(null);
              }}
              placeholder={
                loadingCountries ? "Cargando países..." : "Seleccionar país"
              }
            />
          </div>
          {selectedCountry && (
            <Select
              value={selectedCity ?? ""}
              options={cities.map((c) => ({ key: c, label: c }))}
              onChange={(val) => setSelectedCity(val)}
              placeholder={
                loadingCities ? "Cargando ciudades..." : "Seleccionar ciudad"
              }
            />
          )}
          <div
            style={{
              fontSize: 11,
              color: "var(--text-secondary)",
              marginTop: 4,
            }}
          >
            Para recomendaciones de clima precisas
          </div>
        </div>
        <div className="form-group">
          <label className="form-label">Foto de la planta *</label>
          <div
            className={`file-upload-area ${dragging ? "dragging" : ""}`}
            onDragOver={(e) => {
              e.preventDefault();
              setDragging(true);
            }}
            onDragLeave={() => setDragging(false)}
            onDrop={(e) => {
              e.preventDefault();
              setDragging(false);
              handleFileChange(e.dataTransfer.files[0] ?? null);
            }}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".jpg,.jpeg,.png,.webp"
              onChange={(e) => handleFileChange(e.target.files?.[0] ?? null)}
            />
            {previewUrl ? (
              <img
                src={previewUrl}
                className="file-upload-preview"
                alt="Preview"
              />
            ) : (
              <>
                <div className="file-upload-icon">📷</div>
                <div
                  style={{ fontWeight: 600, color: "var(--text-secondary)" }}
                >
                  Arrastra tu foto aquí o haz clic para seleccionar
                </div>
                <div className="file-upload-hint">
                  JPG, PNG, WEBP — La IA analizará la salud de la planta
                </div>
              </>
            )}
          </div>
          {file && (
            <div
              style={{
                marginTop: 8,
                fontSize: 12,
                color: "var(--text-secondary)",
              }}
            >
              📎 {file.name}
            </div>
          )}
          <div
            style={{
              fontSize: 11,
              color: "var(--text-secondary)",
              marginTop: 6,
              fontStyle: "italic",
            }}
          >
            💡 Para mejor análisis: que la planta se vea clara, con buena luz y
            sin objetos de fondo
          </div>
        </div>
        {errorMsg && (
          <div
            style={{
              background: "#ffe0e0",
              border: "1.5px solid #e05a5a",
              borderRadius: 12,
              padding: "10px 14px",
              fontSize: 13,
              color: "#c94444",
              fontWeight: 600,
            }}
          >
            {errorMsg}
          </div>
        )}
        {createPlant.isPending && (
          <div
            style={{
              background: "var(--primary-bg)",
              border: "1.5px solid var(--primary)",
              borderRadius: 12,
              padding: "12px 16px",
              fontSize: 13,
              color: "var(--primary-active)",
              fontWeight: 600,
              display: "flex",
              alignItems: "center",
              gap: 8,
            }}
          >
            <div
              className="spinner"
              style={{ width: 20, height: 20, borderWidth: 2 }}
            />
            La IA está analizando tu planta... esto puede tomar unos segundos
            🤖🌿
          </div>
        )}
      </Modal>

      {/* Modal: Confirmar eliminación */}
      <Modal
        open={confirmDeleteId !== null}
        title="🗑 Eliminar planta"
        onClose={() => setConfirmDeleteId(null)}
        footer={
          <>
            <Button onClick={() => setConfirmDeleteId(null)}>Cancelar</Button>
            <Button
              type="primary"
              danger
              loading={deletePlant.isPending}
              onClick={handleConfirmDelete}
            >
              Sí, eliminar
            </Button>
          </>
        }
      >
        ¿Estás segura de que quieres eliminar esta planta? Esta acción no se
        puede deshacer y se perderá todo su historial.
      </Modal>

      <Loading active={createPlant.isPending} />
    </div>
  );
}
