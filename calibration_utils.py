PARAMETER_BOUNDS = {
    "DroughtStressThreshold": (0.0, 1.0),
}
def constrain_value(pname, value):
    if pname not in PARAMETER_BOUNDS:
        return value

    lower, upper = PARAMETER_BOUNDS[pname]
    return max(lower, min(upper, value))

def update_parameter_values(ps, params):
    for sampled_name, sampled_value in params.items():
        # separate array index
        parts = sampled_name.rsplit("_", 1)
        if len(parts) == 2 and parts[1].isdigit():
            base_name = parts[0]
            position_in_array = int(parts[1])
        else:
            base_name = sampled_name
            position_in_array = None

        # 1. exact match
        if base_name in ps["species"]:
            pname = base_name
            ptype = "species"
            is_factor = False
        elif base_name in ps["cultivar"]:
            pname = base_name
            ptype = "cultivar"
            is_factor = False
        # 2. if no exact match, check whether sampled value is a scaling factor
        elif base_name.endswith("Factor"):
            candidate = base_name.removesuffix("Factor")

            if candidate in ps["species"]:
                pname = candidate
                ptype = "species"
                is_factor = True
            elif candidate in ps["cultivar"]:
                pname = candidate
                ptype = "cultivar"
                is_factor = True
            else:
                raise KeyError(f"Unknown parameter: {sampled_name}")
        else:
            raise KeyError(f"Unknown parameter: {sampled_name}")

        # check if the parameter is [data, unit] or [data]
        param_all = ps[ptype][pname]
        has_unit = (isinstance(param_all, list) and len(param_all) == 2 and isinstance(param_all[1], str))
        if has_unit:
            param_val = param_all[0]
        else:
            param_val = param_all

        # explicitly specificed position in array
        if position_in_array is not None:
            if is_factor:
                new_value = param_val[position_in_array] * sampled_value
            else:
                new_value = sampled_value

            param_val[position_in_array] = constrain_value(pname, new_value)
        else:
            # default target positions
            if pname == "VernalisationRequirement":
                indices = range(1, 2)
            elif pname == "BaseDaylength":
                indices = range(2, 4)
            elif pname == "DaylengthRequirement":
                indices = range(1, 4)
            elif isinstance(param_val, list):
                indices = range(len(param_val))
            else:
                indices = None

            # check if the parameter is an array
            if indices is not None:
                for index in indices:
                    if is_factor:
                        new_value = param_val[index] * sampled_value
                    else:
                        new_value = sampled_value

                    param_val[index] = constrain_value(pname, new_value)
            else:
                if is_factor:
                    new_value = param_val * sampled_value
                else:
                    new_value = sampled_value

                param_val = constrain_value(pname, new_value)

                # param_val is a scalar copy, so assign it back to the original parameter structure
                if has_unit:
                    ps[ptype][pname][0] = param_val
                else:
                    ps[ptype][pname] = param_val

            # additional parameter changes
            if pname == "StageTemperatureSum" and is_factor:
                ps["cultivar"]["BeginSensitivePhaseHeatStress"][0] *= sampled_value
                ps["cultivar"]["EndSensitivePhaseHeatStress"][0] *= sampled_value

                ps["cultivar"]["HeatSumIrrigationStart"] *= sampled_value
                ps["cultivar"]["HeatSumIrrigationEnd"] *= sampled_value
    return ps
