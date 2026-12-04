# Conjuntos difusos y calibración demostrativa

`POST /fuzzy_sets` guarda una definición versionada, sus criterios y dos anclajes documentados. `POST /memberships` conserva el caso, la versión del conjunto, la regla, el valor observado, las fuentes, el procedimiento, las limitaciones y el responsable. La regla lineal demostrativa admite pertenencia creciente o decreciente y acota el resultado al intervalo de cero a uno. La falta de un valor conserva el grado como desconocido.

La evaluación se registra pendiente de revisión. `POST /memberships/{id}/review` guarda una decisión humana sin cambiar el perfil epistemológico. La pertenencia difusa se refiere al conjunto calibrado. La incertidumbre estadística y la fundamentación se registran por sus propios mecanismos.

`POST /configurations` guarda un caso, condiciones y resultado referenciados, trayectorias alternativas y proposiciones hipotéticas de necesidad, suficiencia, causalidad conjuntural, equifinalidad y asimetría. El motor fsQCA y la calibración avanzada quedan postergados.
