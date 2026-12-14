from __future__ import annotations

from fastapi.testclient import TestClient

from main import app


def test_api_lifecycle_and_exports() -> None:
    with TestClient(app) as client:
        # 1. Health check
        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"

        # 2. Listar proyectos (debe existir al menos el proyecto semilla de la foto)
        projects_res = client.get("/api/projects")
        assert projects_res.status_code == 200
        projects = projects_res.json()
        assert len(projects) >= 1

        # 3. Crear una copia aislada del proyecto semilla para probar edición, exportación y borrado
        seed_res = client.post("/api/projects/seed-demo")
        assert seed_res.status_code == 201
        project = seed_res.json()
        project_id = project["id"]
        assert len(project["factores"]) == 14
        assert project["decision"]["cuadrante_ganador"] == "FA"
        assert len(project["estrategias"]) == 4
        assert project["canvas"] is not None

        # 4. Editar factores (cambiar #3 O a Alto y #2 A a Bajo para forzar ganador FO)
        edited_factors = project["factores"]
        for f in edited_factors:
            if f["numero"] == 3:
                f["impacto"] = "Alto"
            if f["numero"] in (2, 4):
                f["impacto"] = "Bajo"

        update_res = client.put(
            f"/api/projects/{project_id}/factors",
            json={"factores": edited_factors},
        )
        assert update_res.status_code == 200
        updated = update_res.json()
        # Ahora F altos = 4, O altos = 3 => FO = 7; A altos = 1 => FA = 5 => Ganador FO!
        assert updated["decision"]["cuadrante_ganador"] == "FO"
        assert updated["decision"]["puntaje_ganador"] == 7

        # 5. Reevaluar determinísticamente vía /evaluate
        eval_res = client.post(f"/api/projects/{project_id}/evaluate")
        assert eval_res.status_code == 200
        assert eval_res.json()["cuadrante_ganador"] == "FO"

        # 6. Exportar Excel (.xlsx) y Word (.docx)
        excel_res = client.get(f"/api/projects/{project_id}/export/excel")
        assert excel_res.status_code == 200
        assert (
            excel_res.headers["content-type"]
            == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        assert len(excel_res.content) > 5000

        word_res = client.get(f"/api/projects/{project_id}/export/word")
        assert word_res.status_code == 200
        assert (
            word_res.headers["content-type"]
            == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
        assert len(word_res.content) > 5000

        # 7. Eliminar el proyecto de prueba
        del_res = client.delete(f"/api/projects/{project_id}")
        assert del_res.status_code == 204
        assert client.get(f"/api/projects/{project_id}").status_code == 404
