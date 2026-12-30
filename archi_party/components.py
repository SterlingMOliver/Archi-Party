from worlds.LauncherComponents import Component, Type, components, launch


def run_client(*args: str) -> None:
    # Lazily import the client (and Kivy) only when the user actually launches it.
    from .client.launch import launch_archi_party_client

    launch(launch_archi_party_client, name="Archi-Party Client", args=args)


components.append(
    Component(
        "Archi-Party Client",
        func=run_client,
        game_name="Archi-Party",
        component_type=Type.CLIENT,
        supports_uri=True,
    )
)
