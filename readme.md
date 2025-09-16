# optimization of a fully etched grating coupler using genetic algorithm

### author:
- Rijuanur Rahman (*M.Tech (IIT (ISM) Dhanbad)*)

## description: 
- a fully etched grating coupler was optimized ( for outcoupling ) using genetic algorithm
    
## features:   

### fixed features considered:

| Parameter                    | Value          |
|------------------------------|----------------|
| Substrate depth              | 2 µm           |
| Buried oxide depth           | 1.1 µm         |
| Silicon waveguide depth      | 250 nm         |
| Etched silicon (SiO₂) depth  | 250 nm         |
| Top cladding                 | 2.5 µm         |
| Polarization angle           | 0  (TE source) |

    
### variable features considered ( to be optimized by the genetic algorithm):

| Parameter        | Type  |
|------------------|-------|
| number of period | int   |
| period length    | float |
| duty cycle       | float |

## genetic algorithm parameters:
   
| Parameter                | Value                     |
|--------------------------|--------------------------|
| Number of generations    | 65 *( was set as 100, but it stopped running after 65)* |
| Num parents mating       | 30                       |
| Solutions per population | 100                      |
| Mutation percent genes   | 80                       |
| Parent selection type    | steady state selection   |
| Crossover type           | single point             |
| Keeping elite parents    | 2                        |

# conclusion: 

- the algorithm worked well 
- and maximum vertical transmission was recored as 43% ( 3.665315444 db loss ) went from 41% at the first generation ( 3.872161433 db loss )
    
- since number of solution per population was set as 100 ( a high number ) the first generation itself could find such a high transmission percentage

- best structure image: 

![Best Structure](best_structure_side_view.png)


# tools used:
- [Python](https://www.python.org/) for coordinating the simulation  
- [Lumerical (LUMAPI)](https://optics.ansys.com/) for FDTD calculations  
- [PyGAD](https://pygad.readthedocs.io/) for the genetic algorithm implementation  