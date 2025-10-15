# adaptive_tls.py
import traci
import traci.constants as tc
import time

SUMO_CMD = ["sumo-gui", "-c", "gebangsim1.sumocfg"]  # ganti "sumo" -> "sumo-gui" kalau mau GUI

# parameter adaptif
MIN_GREEN = 5
MAX_GREEN = 30
EXTEND_STEP = 2      # tambahan per cycle bila antrean ada
QUEUE_THRESHOLD = 3  # jika kendaraan >= ini, perpanjang

def get_loop_vehicle_count(loop_id):
    return traci.inductionloop.getLastStepVehicleNumber(loop_id)

def adaptive_control(tls_id, loop_ids, phase_index):
    # baca jumlah kendaraan di setiap loop (pendekatan)
    counts = [get_loop_vehicle_count(loop) for loop in loop_ids]
    total = sum(counts)
    return total

def main():
    traci.start(SUMO_CMD)
    tls_id = "J32"  # ganti sesuai id di net.xml/tlLogic
    loop_ids = ["e1_0","e1_1","e1_2","e1_3","e1_4","e1_5"]  # sesuai detectors.add.xml

    try:
        while traci.simulation.getMinExpectedNumber() > 0:
            traci.simulationStep()

            # baca fase sekarang
            current_phase = traci.trafficlight.getPhase(tls_id)
            # kalkulasi beban
            load = adaptive_control(tls_id, loop_ids, current_phase)

            # dapatkan durasi saat ini
            phase_duration = traci.trafficlight.getPhaseDuration(tls_id)

            # logika sederhana: jika load besar perpanjang hijau sampai batas maksimum
            if load >= QUEUE_THRESHOLD:
                new_dur = min(phase_duration + EXTEND_STEP, MAX_GREEN)
                traci.trafficlight.setPhaseDuration(tls_id, new_dur)
            else:
                # kembalikan ke MIN_GREEN
                if phase_duration > MIN_GREEN:
                    traci.trafficlight.setPhaseDuration(tls_id, MIN_GREEN)

        traci.close()
    except Exception as e:
        print("Error:", e)
        traci.close()

if __name__ == "__main__":
    main()
