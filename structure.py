import lumerical_setup
from datetime import datetime
import os
import uuid


def create_grating_coupler_periodic(
    num_periods: int,
    period_length: float,
    duty_cycle: float,
    substrate_depth: float = 2.0e-6,
    box_depth: float = 1.1e-6,
    silicon_depth: float = 250e-9,
    grating_depth: float = 250e-9,
    grating_start_x: float = None,
    x_span: float = 30e-6,
    y_span: float = 6.0e-6,
    cladding_top: float = 2.5e-6,
    polarization_angle: int = 0,
):
    total_grating_length = num_periods * period_length

    if grating_start_x is None:
        grating_start_x = -0.5 * x_span + 10e-6
    

    y_sub_min = -(substrate_depth + box_depth)
    y_sub_max = -box_depth
    y_box_min = -box_depth
    y_box_max = 0.0
    y_si_min = 0.0
    y_si_max = silicon_depth
    y_clad_min = silicon_depth
    y_clad_max = cladding_top
    etch_y_min = silicon_depth - grating_depth
    etch_y_max = silicon_depth

    base_dir = os.path.dirname(__file__)
    base_temp_dir = os.path.join(base_dir, "fsp_files", "temp_lumerical_runs")
    os.makedirs(base_temp_dir, exist_ok=True)
    unique_temp_id = f"{os.getpid()}_{uuid.uuid4().hex}"
    this_sim_temp_dir = os.path.join(base_temp_dir, unique_temp_id)
    os.makedirs(this_sim_temp_dir, exist_ok=True)

    lumapi = lumerical_setup.load_lumapi()
    gc = lumapi.FDTD(hide=True)
    gc.deleteall()

    gc.setresource("FDTD", 1, "device type", "CPU");

    gc.addfdtd()
    gc.set("dimension", "2D")
    gc.set("x span", x_span)
    gc.set("y max", y_clad_max)
    gc.set("y min", y_sub_min)
    gc.set("z span", 0)
    gc.set("mesh accuracy", 3)
    gc.set("x min bc", "PML")
    gc.set("x max bc", "PML")
    gc.set("y min bc", "PML")
    gc.set("y max bc", "PML")

    gc.addrect()
    gc.set("name", "substrate")
    gc.set("material", "Si (Silicon) - Palik")
    gc.set("x span", x_span)
    gc.set("y min", y_sub_min)
    gc.set("y max", y_sub_max)
    gc.set("z span", 0)

    gc.addrect()
    gc.set("name", "BOX")
    gc.set("material", "SiO2 (Glass) - Palik")
    gc.set("x span", x_span)
    gc.set("y min", y_box_min)
    gc.set("y max", y_box_max)
    gc.set("z span", 0)

    gc.addrect()
    gc.set("name", "WG")
    gc.set("material", "Si (Silicon) - Palik")
    gc.set("x span", x_span)
    gc.set("y min", y_si_min)
    gc.set("y max", y_si_max)
    gc.set("z span", 0)

    gc.addrect()
    gc.set("name", "cladding")
    gc.set("material", "SiO2 (Glass) - Palik")
    gc.set("x span", x_span)
    gc.set("y min", y_clad_min)
    gc.set("y max", y_clad_max)
    gc.set("z span", 0)

    trench_width = duty_cycle * period_length

    for p in range(num_periods):
        period_x0 = grating_start_x + p * period_length
        trench_x0 = period_x0
        trench_x1 = trench_x0 + trench_width
        trench_center_x = 0.5 * (trench_x0 + trench_x1)
        gc.addrect()
        gc.set("name", f"trench_p{p:03d}")
        gc.set("material", "SiO2 (Glass) - Palik")
        gc.set("x", trench_center_x)
        gc.set("x span", trench_x1 - trench_x0)
        gc.set("y min", etch_y_min)
        gc.set("y max", etch_y_max)
        gc.set("z span", 0)

    gc.addgaussian()
    gc.set("name", "gaussian_beam")
    gc.set("injection axis", "x")
    gc.set("direction", "Forward")
    gc.set("x", grating_start_x - 2e-6)
    gc.set("y min", y_si_min)
    gc.set("y max", y_si_max)
    gc.set("amplitude", 2)
    gc.set("polarization angle", polarization_angle)
    gc.set("wavelength start", 1550e-9)
    gc.set("wavelength stop", 1550e-9)
    gc.set("waist radius w0", 1e-6)
    gc.set("angle theta", 0)

    gc.addpower()
    gc.set("name", "waveguide_end_transmission")
    gc.set("monitor type", "Linear Y")
    gc.set("x", x_span / 2 - 0.5e-6)
    gc.set("y min", y_si_min)
    gc.set("y max", y_si_max)

    gc.addpower()
    gc.set("name", "waveguide_back_reflection")
    gc.set("monitor type", "Linear Y")
    gc.set("x", -0.5 * x_span + 1.5e-6)
    gc.set("y min", y_si_min)
    gc.set("y max", y_si_max)

    # gc.addmovie()
    # gc.set("name", "movie_monitor")
    # gc.set("monitor type", "2D Z-normal")
    # gc.set("x span", x_span)
    # gc.set("y span", y_span)

    y_up = y_si_max + 0.8e-6 
    x_min_vertical_coupling = grating_start_x - 1e-6
    x_max_vertical_coupling = grating_start_x + total_grating_length + 1e-6

    gc.addpower()
    gc.set("name", "vertical_transmission")
    gc.set("monitor type", "Linear X")
    gc.set("y", y_up)
    gc.set("x min", x_min_vertical_coupling)
    gc.set("x max", x_max_vertical_coupling)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"gc_periodic_{num_periods}p_{int(duty_cycle*100)}dc_{timestamp}.fsp"
    filepath = os.path.join(this_sim_temp_dir, filename)
    gc.save(filepath)
    return gc


if __name__ == "__main__":
    gc = create_grating_coupler_periodic(
        num_periods=29,
        period_length=9.218553317123104e-07,
        duty_cycle=0.20462517454622062,
        substrate_depth=2e-6,
        box_depth=3e-6,
        silicon_depth=220e-9,
        grating_depth=220e-9,
        x_span=60e-6,
    )

    gc.run()

    print(gc.getresult("vertical_transmission", "T"))
