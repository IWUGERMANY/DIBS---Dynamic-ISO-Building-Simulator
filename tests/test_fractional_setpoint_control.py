"""Demand selection with exact setpoints and nonnegative thermal demands.

Run with Python and PYTHONPATH=src: python -m unittest discover -s tests -v.
Only synthetic buildings and forced free-temperature trials; no weather/data.
"""
import inspect
from pathlib import Path
import unittest

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"iso_simulator"))
from building_physics import Building


class SetpointControlTests(unittest.TestCase):
    def flags(self, free, heating=20.63, cooling=24.37):
        building = object.__new__(Building)
        building.t_set_heating, building.t_set_cooling = heating, cooling
        def trial(load, *args):
            self.assertEqual(load, 0)
            building.t_air = free
        building.calc_temperatures_crank_nicolson = trial
        building.has_demand(1, 2, 3, 4)
        return building.has_heating_demand, building.has_cooling_demand

    def test_fractional_false_heating_and_cooling_regressions(self):
        self.assertTrue(round(20.64, 1) < 20.63)
        self.assertTrue(round(24.36, 1) > 24.37)
        self.assertEqual(self.flags(20.64), (False, False))
        self.assertEqual(self.flags(24.36), (False, False))
        self.assertEqual(self.flags(20.62), (True, False))
        self.assertEqual(self.flags(24.38), (False, True))

    def test_equality_and_numerical_tolerance(self):
        for value in (20.63, 24.37, 20.63-0.5e-9, 24.37+0.5e-9):
            self.assertEqual(self.flags(value), (False, False))
        self.assertEqual(self.flags(20.63-2e-9), (True, False))
        self.assertEqual(self.flags(24.37+2e-9), (False, True))

    def test_integer_threshold_has_no_artificial_rounding_deadband(self):
        self.assertEqual(self.flags(19.99, 20, 26), (True, False))
        self.assertEqual(self.flags(20, 20, 26), (False, False))
        self.assertEqual(self.flags(26, 20, 26), (False, False))
        self.assertEqual(self.flags(26.01, 20, 26), (False, True))

    def test_decisions_never_select_a_mode_with_opposite_temperature_difference(self):
        for heating, cooling in ((20, 26), (20.63, 24.37), (20.96, 24.03)):
            for step in range(1500, 3001):
                free = step/100
                heat, cool = self.flags(free, heating, cooling)
                self.assertFalse(heat and cool)
                if heat:
                    self.assertLess(free, heating)
                if cool:
                    self.assertGreater(free, cooling)

    def test_import_is_repository_source(self):
        self.assertTrue(Path(inspect.getsourcefile(Building)).resolve().is_relative_to(Path(__file__).resolve().parents[1]))

    def test_real_rc_solver_preserves_demand_signs(self):
        import supply_system
        import emission_system
        fixture = dict(scr_gebaeude_id='SYNTHETIC_PRECISION', plz='68159', hk_geb='test', uk_geb='test',
            max_occupancy=10, wall_area_og=200, wall_area_ug=0,
            window_area_north=10, window_area_east=10, window_area_south=10, window_area_west=10,
            roof_area=100, net_room_area=200, energy_ref_area=200, base_area=100,
            gross_base_area=115, building_height=6, net_volume=600, gross_volume=690,
            envelope_area=415, lighting_load=8, lighting_control=500,
            lighting_utilisation_factor=.45, lighting_maintenance_factor=.9,
            aw_construction=1, shading_device=0, shading_solar_transmittance=.3,
            glass_solar_transmittance=.6, glass_solar_shading_transmittance=.2,
            glass_light_transmittance=.65, u_windows=1.3, u_walls=.5, u_roof=.3,
            u_base=.5, temp_adj_base=.5, temp_adj_walls_ug=.5,
            ach_inf=.3, ach_win=.1, ach_vent=.8, heat_recovery_efficiency=.7,
            thermal_capacitance=165000, t_set_heating=20.63, t_start=20.63,
            t_set_cooling=24.37, night_flushing_flow=0,
            max_heating_energy_per_floor_area=float('inf'),
            max_cooling_energy_per_floor_area=-float('inf'),
            heating_supply_system='GasBoilerCondensingFrom95',
            cooling_supply_system='AirCooledPistonScroll',
            heating_emission_system='AirConditioning', cooling_emission_system='AirConditioning',
            dhw_system='NoDHW')
        # The legacy constructor takes class objects and fewer geometry fields.
        fixture = {k: v for k, v in fixture.items() if k in inspect.signature(Building).parameters}
        for key in ('heating_supply_system', 'cooling_supply_system'):
            fixture[key] = getattr(supply_system, fixture[key])
        for key in ('heating_emission_system', 'cooling_emission_system'):
            fixture[key] = getattr(emission_system, fixture[key])
        heated, cooled = 0, 0
        for outside in (-5, 10, 20, 30, 40):
            for gains in (0, 500, 5000):
                for solar in (0, 1000, 8000):
                    building = Building(**fixture)
                    building.calc_h_ve_adj(12, outside, 7, 18)
                    building.solve_building_energy(gains, solar, outside, 22)
                    self.assertGreaterEqual(building.heating_demand, 0)
                    self.assertLessEqual(building.cooling_demand, 0)
                    heated += building.heating_demand > 0
                    cooled += building.cooling_demand < 0
        self.assertGreater(heated, 0)
        self.assertGreater(cooled, 0)


if __name__ == '__main__':
    unittest.main()
