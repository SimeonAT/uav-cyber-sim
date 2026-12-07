"""
Configuration module for UAV-CYBER-SIM.

Defines system paths, base communication ports, and a color enum for UAV visualization.
"""

from enum import IntEnum, StrEnum
from pathlib import Path

# --- System Paths ---
HOME = Path.home()
QGC_PATH = HOME / "QGroundControl.AppImage"
QGC_INI_PATH = HOME / ".config" / "QGroundControl.org" / "QGroundControl Daily.ini"
ARDUPILOT_VEHICLE_PATH = HOME / "ardupilot" / "Tools" / "autotest" / "sim_vehicle.py"
ARDUPILOT_GAZEBO_MODELS = HOME / "ardupilot_gazebo" / "models"

# --- Local Paths ---
ROOT = Path(__file__).parent
ARDU_LOGS_PATH = (ROOT / "ardupilot_logs").resolve()
LOGS_PATH = (ROOT / "logs").resolve()
VEH_PARAMS_PATH = (ROOT / "params/vehicle.parm").resolve()
SIM_PARAMS_PATH = (ROOT / "params/simulation.py").resolve()
DATA_PATH = (ROOT / "data").resolve()

# --- PX4 Specific Paths ---
PX4_AUTOPILOT_PATH = HOME / "PX4-Autopilot"
PX4_BUILD_PATH = PX4_AUTOPILOT_PATH / "build" / "px4_sitl_default"

# PX4_GAZEBO_MODELS = HOME / "uav-cyber-sim" / "simulator" / "models-px4"
PX4_GAZEBO_MODELS = (
  HOME / "PX4-Autopilot" / "Tools" / "simulation"
  / "gazebo-classic" / "sitl_gazebo-classic" / "models"
)

"""
Seconds to wait for a MAVLink packet before timing out.
"""
TIMEOUT = 0.1

# Ensure logs directory exists (can be cleaned later)
ARDU_LOGS_PATH.mkdir(parents=True, exist_ok=True)

class BasePort(IntEnum):
    """
    Base ports for QGroundControl(QGC), ArduPilot (ARP), Ground control Station (GCS),
    and Oracle.

    - QGC and ARP ports increment by +10 per UAV instance.
    - GCS ports increment by +10 per GCS instance.
    - Oracle uses a fixed port.

    All components except QGC connect to the UAVLogic.
    QGC connects directly to ArduPilot (SITL).
    Gazebo connects to ArduPilot via UDP 9002 (to ArduPilot) and 9003 (from ArduPilot).
    """

    # ONE-PER-UAV PORTS
    ARP = 5760  # ArduPilot master port (TCP: PROXY->ARP)
    ARP2 = 5762  # ArduPilot SERIAL1 (TCP: auto-opened by SITL)
    ARP3 = 5763  # ArduPilot SERIAL2 (TCP: auto-opened by SITL)
    QGC = 5763  # QGroundControl (TCP: QGC->ARP). it must be 5762 or 5763.
    LOG = 14551  # Vehicle(TCP: PROXY->LOGIC)
    #
    # UCI NOTE: The original GCS port used in the original `uav-cyber-sim` source code is
    #           port number 14555, with each additional GCS having a port offset of +10
    #           (as stated above).
    #
    #           However, a base port of 14555, with offsets of +10 for each instance,
    #           overlaps with PX4's default MAVLink port ranges as specified in
    #           `px4-rc.mavlink`:
    #           https://github.com/SimeonAT/PX4-Autopilot/blob/uav-cyber-sim/ROMFS/px4fmu_common/init.d-posix/px4-rc.mavlink
    #
    #           As a result, we changed the GCS base port from 14555 to 5760 to avoid overlap
    #           with PX4's MAVLink port ranges.
    #
    GCS = 5760  # Ground Control Station(UDP: LOGIC->GCS)
    RID_UP = 14556  # Remote ID (LOGIC->ORC)
    RID_DOWN = 14557  # Remote ID (ORC->LOGIC)
    RID_DATA = 14558  # Remote ID (PROXY->LOGIC) internal

    # PX4 PORTS
    #
    # UCI NOTE: We modified the PX4 source code to set the first PX4 instance to be given port 16000, and offset
    #           of +1 is is added each time for each new PX4 instance.
    #
    #           https://discuss.px4.io/t/running-gazebo-simulation-with-more-than-10-drones/21690/2
    #           https://discuss.px4.io/t/how-to-connect-to-multiple-vehicles-with-system-id-greater-than-9/26595/5
    #
    PX4 = 16000         # PX4 offboard base port (UDP: PROXY -> PX4)
    PX4_QGC = 14550     # QGroundControl (UDP: QGC -> PX4)

    # ONE-PER-GCS PORTS
    GCS_ZMQ = 30000  # GCS ZMQ (GCS->ORC)

""" Creates a per-instance PX4 working directory for a given drone in the simulation.
    https://github.com/PX4/PX4-Autopilot/pull/9088
"""
def px4_create_data_path(instance_num: int):
   return (ROOT / "data" / f"px4-instance-{instance_num}").resolve()

"""
PX4 UDP offboard base port starts at 14540 and will be +1 for each instance < 9.
    All instances >= 9 will be assigned to port 14549.
    https://docs.px4.io/main/en/simulation/#default-px4-mavlink-udp-ports
"""
def px4_offboard_port(base_port=BasePort.PX4, port_offset=0):
  sdk_udp_port = base_port + port_offset
  # if sdk_udp_port > 14549:
  #   sdk_udp_port = 14549
  return sdk_udp_port

def ap_to_px4_offset(ap_port_offset):
  assert(ap_port_offset % 10 == 0)
  port_offset = int(ap_port_offset / 10)
  return port_offset

# --- UAV Visualization Colors ---
class Color(StrEnum):
    """Enum for supported UAV marker colors in visualizations."""

    BLUE = "blue"
    GREEN = "green"
    RED = "red"
    ORANGE = "orange"
    YELLOW = "yellow"
    BLACK = "black"
    WHITE = "white"

    def __str__(self) -> str:
        return self.value

    def __repr__(self) -> str:
        return self.value

    @property
    def emoji(self) -> str:
        """Return the emoji representation of the color."""
        return {
            Color.BLUE: "🟦",
            Color.GREEN: "🟩",
            Color.RED: "🟥",
            Color.ORANGE: "🟧",
            Color.YELLOW: "🟨",
            Color.BLACK: "⬛",
            Color.WHITE: "⬜",
        }[self]


Colors = list[Color]
# --- Environment Setup Commands ---
ENV_CMD_PYT = None
ENV_CMD_ARP = "source ~/.profile"
ENV_CMD_GAZ = "source ~/.profile"
ENV_CMD_PX4 = "source ~/.profile"