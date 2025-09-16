import pygad
import numpy as np
from structure import create_grating_coupler_periodic
import csv

X_SPAN = 30e-6
LOG_FILE = "ga_log.txt"
CSV_ELITE_FILE_NAME = "ga_results_elite.csv"
CSV_DATA_FILE_NAME = "ga_results_all.csv"

csv_elite_f = None
csv_elite_writer = None
csv_elite_row_counter = 0
csv_data_f = None
csv_data_writer = None
csv_data_row_counter = 0

def fitness_func(ga_instance, solution, solution_idx):
    global csv_data_row_counter

    num_periods = int(solution[0])
    period_length = solution[1]
    duty_cycle = solution[2]

    total_length = num_periods * period_length
    if total_length > X_SPAN:
        return -1e6
    
    gc = None

    try:
        gc = create_grating_coupler_periodic(
            num_periods=num_periods,
            period_length=period_length,
            duty_cycle=duty_cycle,
            substrate_depth=2e-6,
            box_depth=3e-6,         
            silicon_depth=220e-9,
            grating_depth=220e-9,
            x_span=60e-6,
        )

        gc.run()

        result = gc.getresult("vertical_transmission", "T")
        power = np.abs(result["T"]).mean()

        if csv_data_writer:
            csv_data_row_counter += 1
            csv_data_writer.writerow([
                csv_data_row_counter,
                num_periods,
                period_length,
                duty_cycle,
                power
            ])
            csv_data_f.flush()

        return power

    except Exception as e:
        print(f"simulation failed: {e}")
        return -1e6
    
    finally:
         if gc:
            try:
                gc.close()
            except:
                pass

    
def on_generation(ga_instance):
    global csv_elite_row_counter

    gen = ga_instance.generations_completed

    best_solution, best_fitness, _ = ga_instance.best_solution(pop_fitness=ga_instance.last_generation_fitness)
    num_periods = int(best_solution[0])
    period_length = float(best_solution[1])
    duty_cycle = float(best_solution[2])

    log_line = (f"generation: {gen} | "
            f"num_periods={num_periods}, "
            f"period_length={period_length:.3e}, "
            f"duty_cycle={duty_cycle:.3f}, "
            f"fitness={best_fitness:.6f}\n")

    file = open(LOG_FILE, "a")
    file.write(log_line)
    file.flush()

    if csv_elite_writer:
        csv_elite_row_counter += 1
        csv_elite_writer.writerow([
            csv_elite_row_counter,
            num_periods,
            period_length,
            duty_cycle,
            best_fitness
        ])
        csv_elite_f.flush()


gene_space = [
    {"low": 5, "high": 40},             # number of periods
    {"low": 100e-9, "high": 2000e-9}, # period length
    {"low": 0.2, "high": 0.8},        # duty cycle
]


ga_instance = pygad.GA(
    num_generations=100,
    num_parents_mating=30,
    fitness_func=fitness_func,
    sol_per_pop=100,
    num_genes=len(gene_space),
    gene_space=gene_space,
    gene_type=[int, float, float],
    mutation_percent_genes=80,
    parent_selection_type="sss",
    crossover_type="single_point",
    keep_parents=2,
    save_solutions=False,
    on_generation=on_generation,
    # parallel_processing= 20
)


if __name__ == "__main__":

    csv_elite_f = open(CSV_ELITE_FILE_NAME, "w", newline="")
    csv_elite_writer = csv.writer(csv_elite_f)
    csv_elite_writer.writerow(["serial_number", "num_periods", "period_length", "duty_cycle", "fitness"])  
    csv_elite_f.flush()

    csv_data_f = open(CSV_DATA_FILE_NAME, "w", newline="")
    csv_data_writer = csv.writer(csv_data_f)
    csv_data_writer.writerow(["serial_number", "num_periods", "period_length", "duty_cycle", "fitness"])   
    csv_data_f.flush()

    ga_instance.run()
    
    if csv_elite_f:
        csv_elite_f.close()
    if csv_data_f:
        csv_data_f.close()

    solution, solution_fitness, solution_idx = ga_instance.best_solution()
    print("best solution parameters:")
    print(f"num_periods   = {int(solution[0])}")
    print(f"period_length = {solution[1]:.3e}")
    print(f"duty_cycle    = {solution[2]:.3f}")
    print(f"best fitness  = {solution_fitness}")
