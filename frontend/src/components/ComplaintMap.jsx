import React, { useEffect, useRef } from "react";
import L from "leaflet";

const URGENCY_COLOR = {
  Emergency: "#dc2626",
  High: "#d97706",
  Medium: "#0284c7",
  Low: "#0d9488",
};

export function ComplaintMap({ complaints = [], height = "360px" }) {
  const containerRef = useRef(null);
  const mapRef = useRef(null);
  const layerRef = useRef(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = L.map(containerRef.current, {
      center: [13.0418, 80.2341],
      zoom: 11,
      scrollWheelZoom: false,
    });

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
      maxZoom: 18,
    }).addTo(map);

    mapRef.current = map;
    layerRef.current = L.layerGroup().addTo(map);

    return () => {
      map.remove();
      mapRef.current = null;
      layerRef.current = null;
    };
  }, []);

  useEffect(() => {
    if (!layerRef.current || !mapRef.current) return;
    layerRef.current.clearLayers();

    const bounds = [];
    complaints.forEach((c) => {
      if (typeof c.latitude !== "number" || typeof c.longitude !== "number") return;
      const color = URGENCY_COLOR[c.final_urgency] || "#0d9488";
      const marker = L.circleMarker([c.latitude, c.longitude], {
        radius: c.final_urgency === "Emergency" ? 9 : 7,
        fillColor: color,
        color: "#0b1f3a",
        weight: 1.5,
        opacity: 1,
        fillOpacity: 0.88,
      });

      marker.bindPopup(
        `<div style="min-width:200px;font-family:Inter,sans-serif;">
          <div style="font-weight:700;font-size:12px;color:#0b1f3a;">${c.complaint_code} · ${c.final_urgency}</div>
          <div style="font-weight:600;font-size:12px;margin-top:3px;">${c.title}</div>
          <div style="font-size:11px;color:#475569;margin-top:4px;">Dept: ${c.final_department}</div>
          <div style="font-size:11px;color:#475569;">Ward: ${c.ward}</div>
          <div style="font-size:11px;color:#0d9488;font-weight:600;margin-top:2px;">Status: ${c.status} · Score: ${c.priority_score}/100</div>
        </div>`
      );
      marker.addTo(layerRef.current);
      bounds.push([c.latitude, c.longitude]);
    });

    if (bounds.length > 0) {
      mapRef.current.fitBounds(bounds, { padding: [30, 30], maxZoom: 13 });
    }
  }, [complaints]);

  return (
    <div className="rounded-xl overflow-hidden border border-slate-200 bg-slate-100">
      <div ref={containerRef} style={{ height, width: "100%" }} />
      <div className="bg-white px-4 py-2 border-t border-slate-200 flex flex-wrap items-center gap-4 text-xs text-slate-600">
        <span className="font-semibold text-navy-900">Map Legend:</span>
        {Object.entries(URGENCY_COLOR).map(([label, hex]) => (
          <span key={label} className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full inline-block" style={{ backgroundColor: hex }} />
            {label}
          </span>
        ))}
      </div>
    </div>
  );
}
