"""Built-in multi-domain presets demonstrating Fuzzy Hypercube v3.0 across diverse fields."""

from typing import Dict, List

from core import AxisSpec, ClusterSpec, DomainProfile, PolarityMode


def industrial_iot_profile() -> DomainProfile:
    """Predictive maintenance for rotating machinery, EV batteries, or grid substations."""
    return DomainProfile(
        domain_id="industrial_iot",
        title="Industrial IoT & Equipment",
        clusters=[
            ClusterSpec(
                name="Mechanical_Thermal",
                axes=[
                    AxisSpec("Bearing Temp", "bearing_temp_c", PolarityMode.OneSidedHigh, 35.0, 95.0, 4.0, unit="C"),
                    AxisSpec("RMS Vibration", "vibration_rms", PolarityMode.OneSidedHigh, 0.5, 8.5, 1.2, unit="mm/s"),
                    AxisSpec("Oil Pressure", "oil_pressure_bar", PolarityMode.OneSidedLow, 1.5, 5.5, 0.5, unit="bar"),
                    AxisSpec("Acoustic Anomaly", "acoustic_db", PolarityMode.OneSidedHigh, 55.0, 95.0, 6.0, unit="dB"),
                ],
            ),
            ClusterSpec(
                name="Electrical_Load",
                axes=[
                    AxisSpec("Stator Current", "stator_amp", PolarityMode.OneSidedHigh, 20.0, 120.0, 15.0, unit="A"),
                    AxisSpec("Phase Imbalance", "phase_imbalance_pct", PolarityMode.OneSidedHigh, 0.0, 8.0, 1.5, unit="%"),
                    AxisSpec("Voltage Drift", "voltage_dev_pct", PolarityMode.Symmetric, -10.0, 10.0, 2.5, unit="%"),
                    AxisSpec("Power Factor", "power_factor", PolarityMode.OneSidedLow, 0.65, 0.99, 0.06),
                ],
            ),
        ],
        alpha_fast=0.35,
        alpha_slow=0.03,
        high_threshold=0.52,
        low_threshold=0.30,
        open_streak_required=3,
        resolve_streak_required=4,
    )


def clinical_icu_profile() -> DomainProfile:
    """ICU patient early-warning monitor (hemodynamic, respiratory, metabolic)."""
    return DomainProfile(
        domain_id="clinical_icu",
        title="Clinical ICU Early-Warning",
        clusters=[
            ClusterSpec(
                name="Hemodynamic",
                axes=[
                    AxisSpec("Heart Rate", "hr_bpm", PolarityMode.Symmetric, 45.0, 135.0, 15.0, unit="bpm"),
                    AxisSpec("Mean Arterial Pressure", "map_mmhg", PolarityMode.OneSidedLow, 55.0, 105.0, 10.0, unit="mmHg"),
                    AxisSpec("Shock Index (HR/SBP)", "shock_index", PolarityMode.OneSidedHigh, 0.5, 1.3, 0.15),
                ],
            ),
            ClusterSpec(
                name="Respiratory",
                axes=[
                    AxisSpec("SpO2 Saturation", "spo2_pct", PolarityMode.OneSidedLow, 86.0, 100.0, 3.0, unit="%"),
                    AxisSpec("Respiratory Rate", "resp_rate", PolarityMode.OneSidedHigh, 12.0, 34.0, 4.0, unit="/min"),
                ],
            ),
            ClusterSpec(
                name="Metabolic_Inflammatory",
                axes=[
                    AxisSpec("Body Temperature", "temp_c", PolarityMode.Symmetric, 35.0, 39.8, 0.6, unit="C"),
                    AxisSpec("Blood Lactate", "lactate_mmol", PolarityMode.OneSidedHigh, 0.5, 5.0, 0.6, unit="mmol/L"),
                    AxisSpec("Urine Output", "urine_ml_kg_h", PolarityMode.OneSidedLow, 0.2, 1.5, 0.3, unit="mL/kg/h"),
                ],
            ),
        ],
        alpha_fast=0.40,
        alpha_slow=0.05,
        high_threshold=0.50,
        low_threshold=0.28,
        open_streak_required=3,
        resolve_streak_required=4,
        quad_labels=[
            "Deteriorating-Drop (Active)",
            "Low-Baseline (Static)",
            "High-Baseline (Static)",
            "Escalating-Spike (Active)",
        ],
    )


def aquaculture_env_profile() -> DomainProfile:
    """Smart aquaculture / intensive pond & greenhouse water-chemistry radar."""
    return DomainProfile(
        domain_id="aquaculture_env",
        title="Smart Aquaculture & Environment",
        clusters=[
            ClusterSpec(
                name="Water_Chemistry",
                axes=[
                    AxisSpec("Dissolved Oxygen", "do_mgl", PolarityMode.OneSidedLow, 2.5, 8.5, 0.8, unit="mg/L"),
                    AxisSpec("pH Level", "ph", PolarityMode.Symmetric, 6.8, 8.8, 0.3),
                    AxisSpec("Free Ammonia NH3", "nh3_mgl", PolarityMode.OneSidedHigh, 0.0, 0.25, 0.04, unit="mg/L"),
                    AxisSpec("Nitrite NO2", "no2_mgl", PolarityMode.OneSidedHigh, 0.0, 2.0, 0.3, unit="mg/L"),
                ],
            ),
            ClusterSpec(
                name="Hydro_Weather",
                axes=[
                    AxisSpec("Water Temp", "water_temp_c", PolarityMode.Symmetric, 22.0, 34.0, 1.5, unit="C"),
                    AxisSpec("Salinity", "salinity_ppt", PolarityMode.Symmetric, 8.0, 28.0, 2.0, unit="ppt"),
                    AxisSpec("Turbidity NTU", "turbidity_ntu", PolarityMode.OneSidedHigh, 5.0, 80.0, 12.0, unit="NTU"),
                ],
            ),
        ],
        alpha_fast=0.35,
        alpha_slow=0.04,
        high_threshold=0.52,
        low_threshold=0.30,
        open_streak_required=3,
        resolve_streak_required=3,
    )


def supply_chain_risk_profile() -> DomainProfile:
    """Enterprise supply-chain & liquidity operational stress radar."""
    return DomainProfile(
        domain_id="supply_chain_risk",
        title="Supply Chain & Operational Risk",
        clusters=[
            ClusterSpec(
                name="Upstream_Logistics",
                axes=[
                    AxisSpec("Supplier Lead Time", "lead_time_days", PolarityMode.OneSidedHigh, 5.0, 45.0, 5.0, unit="days"),
                    AxisSpec("Late Delivery Rate", "late_rate_pct", PolarityMode.OneSidedHigh, 0.0, 35.0, 6.0, unit="%"),
                    AxisSpec("Freight Spot Index", "freight_idx", PolarityMode.OneSidedHigh, 80.0, 260.0, 25.0),
                    AxisSpec("Defect Rate", "defect_pct", PolarityMode.OneSidedHigh, 0.2, 6.0, 1.0, unit="%"),
                ],
            ),
            ClusterSpec(
                name="Inventory_Liquidity",
                axes=[
                    AxisSpec("Days of Cover", "days_of_cover", PolarityMode.OneSidedLow, 5.0, 45.0, 4.0, unit="days"),
                    AxisSpec("Backlog Ratio", "backlog_ratio", PolarityMode.OneSidedHigh, 0.5, 3.0, 0.4),
                    AxisSpec("Cash Conversion Gap", "ccc_days", PolarityMode.OneSidedHigh, 15.0, 90.0, 8.0, unit="days"),
                ],
            ),
        ],
        alpha_fast=0.25,
        alpha_slow=0.02,
        high_threshold=0.52,
        low_threshold=0.30,
        open_streak_required=2,
        resolve_streak_required=3,
    )


_REGISTRY: Dict[str, DomainProfile] = {
    "industrial_iot": industrial_iot_profile(),
    "clinical_icu": clinical_icu_profile(),
    "aquaculture_env": aquaculture_env_profile(),
    "supply_chain_risk": supply_chain_risk_profile(),
}


def get_domain_profile(domain_id: str) -> DomainProfile:
    if domain_id not in _REGISTRY:
        raise KeyError(f"Unknown domain_id '{domain_id}'. Available: {sorted(_REGISTRY.keys())}")
    return _REGISTRY[domain_id]


def list_domain_profiles() -> List[str]:
    return sorted(_REGISTRY.keys())
