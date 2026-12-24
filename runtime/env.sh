# Sourced by run.sh and doctor.sh
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
export LANG=C.UTF-8 LC_ALL=C.UTF-8 PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
export PATH=/usr/bin:/bin:/usr/sbin:/sbin:/usr/local/bin:$PATH
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV AMENT_PREFIX_PATH COLCON_PREFIX_PATH CMAKE_PREFIX_PATH
[[ -f /opt/ros/humble/setup.bash && -f "$KIT/ros/install/local_setup.bash" ]] || { echo 'Run bash install.sh first' >&2; exit 1; }
source /opt/ros/humble/setup.bash
source "$KIT/ros/install/local_setup.bash"
export WEBOTS_HOME="${WEBOTS_HOME:-$KIT/.deps/webots}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-76}"
export PYTHONPATH="$KIT/runtime/trio:$KIT/runtime/sim:$KIT/runtime/model:$KIT/runtime:$KIT:$PYTHONPATH"
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp PYTHONUNBUFFERED=1
