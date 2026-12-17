def artifact_sorter(artifacts: list[dict]) -> list[dict]:
    return sorted(artifacts, key=lambda a: a["power"], reverse=True)


def power_filter(mages: list[dict], min_power: int) -> list[dict]:
    return list(filter(lambda m: m["power"] >= min_power, mages))


def spell_transformer(spells: list[str]) -> list[str]:
    return list(map(lambda s: "* " + s + " *", spells))


def mage_stats(mages: list[dict]) -> dict:
    return {
        "max_power": max(mages, key=lambda m: m["power"])["power"],
        "min_power": min(map(lambda m: m["power"], mages)),  # map alternative
        "avg_power": round(
            sum(map(lambda m: m["power"], mages)) / len(mages), 2)
    }


if __name__ == "__main__":
    # Lambda Sanctum Test Data
    artifacts = [
        {'name': 'Storm Crown', 'power': 96, 'type': 'accessory'},
        {'name': 'Lightning Rod', 'power': 120, 'type': 'accessory'},
        {'name': 'Storm Crown', 'power': 89, 'type': 'accessory'},
        {'name': 'Ice Wand', 'power': 74, 'type': 'weapon'}
    ]
    mages = [
        {'name': 'Kai', 'power': 66, 'element': 'ice'},
        {'name': 'Nova', 'power': 79, 'element': 'fire'},
        {'name': 'Zara', 'power': 79, 'element': 'lightning'},
        {'name': 'River', 'power': 91, 'element': 'wind'},
        {'name': 'Rowan', 'power': 65, 'element': 'lightning'},
    ]
    spells = ['lightning', 'freeze', 'blizzard', 'meteor']

    print("Testing artifact sorter...")
    sorted_artifacts = artifact_sorter(artifacts)
    first, second = sorted_artifacts[0], sorted_artifacts[1]
    print(f"{first['name']} ({first['power']} power) comes before "
          f"{second['name']} ({second['power']} power)")

    print("\nTesting power filter...")
    strong = power_filter(mages, 70)
    print(f"Mages with power >= 70: {[m['name'] for m in strong]}")

    print("\nTesting spell transformer...")
    print(" ".join(spell_transformer(spells)))

    print("\nTesting mage stats...")
    print(mage_stats(mages))
