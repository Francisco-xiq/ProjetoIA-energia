"""
Módulo que faz requisições à API da SmartCampus para obter contas de energia
dos blocos monitorados e assim formar a base de dados.

Autor: João Matheus Villarim
"""
import requests
import json

base_url = "https://set.lsd.ufcg.edu.br/service/rest/withoutauth/building"
buildings = {
    "Bloco_CO": "54c9be5ae4b0411fff10e8a8",
    "Bloco_Camilo_de_Lelis": "6499bdf3e4b03e6c28dafa6b",
    "Bloco_Central_de_Labs": "6499bf43e4b03e6c28dafa77",
    "Bloco_CN": "6499be51e4b03e6c28dafa6f",
    "Bloco_LAT": "6499bf82e4b03e6c28dafa7f",
    "Bloco_LSP": "6499c066e4b03e6c28dafa8b",
    "Bloco_Reitoria": "6499bfd0e4b03e6c28dafa83",
    "Bloco_POP": "6499bd05e4b03e6c28dafa5b",
    "Bloco_SPLAB": "6499bf5ee4b03e6c28dafa7b",
    "Bloco_CEEI": "65c12301e4b02be4d90dec1c",
    "Bloco_CG": "6499c02ce4b03e6c28dafa87",
}
years = {
    2025: {"start": 1735700400000, "end": 1767236399999},
    2024: {"start": 1704078000000, "end": 1735700399999},
    2023: {"start": 1672542000000, "end": 1704077999999},
    2022: {"start": 1641006000000, "end": 1672541999999},
    2021: {"start": 1609470000000, "end": 1641005999999},
    2020: {"start": 1577847600000, "end": 1609469999999}
}


def get_year_monthly_stats(building_id: str,
                           start: int,
                           end: int) -> list[dict] | None:
    """
    Recupera as estatísticas de consumo e custo de energia de um prédio no
    período [start, end] com granularidade de um mês.
    Recomenda-se utilizar um intervalo com duração máxima de um ano.

    Args:
        building_id (str): identificador único do prédio.
        start (int): início do intervalo.
        end (int): fim do intervalo.

    Returns:
        list[dict] | None: uma lista de statements referentes a cada mês no
            período analisado, ou sem retorno em caso de erro. 
    """
    url = f"{base_url}/{building_id}/statistics"
    payload = {
        "start": start,
        "end": end,
        "source": "BILLED",
        "aggregationType": "MONTH",
        "reallocate": True
    }
    try:
        response = requests.get(url, params=payload)
        response.raise_for_status()
        return json.loads(response.content.decode("utf-8"))
    except:
        print(
            f"Erro ao obter estatísticas do prédio {building_id} no intervalo [{start}, {end}]")


def filter_data_from_stats(statements: list[dict],
                           building_id: str):
    """
    Remove campos desnecessários para o processamento dos dados, uma vez que
    não apresentam nenhuma informação.
    Mantém apenas os campos "timestamp", "value", e "balance".
    Além disso, adiciona o campo "buildingId" em cada um, com o valor passado
    como argumento.

    Args:
        stats (dict): item da lista de resposta a ser filtrado.
    """
    fields_to_remove = [
        "timeType",
        "mean",
        "appliance",
        "phases",
        "status"
    ]
    for statement in statements:
        statement.update({"buildingId": building_id})
        for key in fields_to_remove:
            del statement[key]


def make_dataset(file_name: str):
    with open(f"./data/{file_name}.csv", "w") as f:
        f.write("building_id,timestamp,consumed,billed\n")
    dataset = []
    for building in buildings:
        for year in years:
            print(f"Recuperando dados de energia do prédio {building} no ano {year}...")
            response = get_year_monthly_stats(building_id=buildings[building],
                                              start=years[year]["start"],
                                              end=years[year]["end"])
            if response:
                filter_data_from_stats(response, buildings[building])
                dataset.extend(response)
    with open(f"./data/{file_name}.csv", "w") as f:
        for statement in dataset:
            f.write(f"{statement["buildingId"]},{statement["timestamp"]},{statement["value"]},{statement["balance"]}\n")

make_dataset("smartufcg_stats")