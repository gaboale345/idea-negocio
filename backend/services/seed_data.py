from __future__ import annotations

from schemas.diagnostic import (
    BusinessModelCanvas,
    CanvasItem,
    FactorItem,
    StrategyItem,
)
from services.strategy_engine import evaluate_strategic_quadrant

CAMBA_TEMA_NEGOCIO = "Delivery Catering para Eventos de Comida Tradicional Camba (Santa Cruz, Bolivia)"

CAMBA_CONTEXTO_ADICIONAL = (
    "Modelo basado en el mapa estratégico del proyecto: servicio especializado en bodas y graduaciones. "
    "Portafolio dividido en Pack Desayuno (Horneados: cuñapé, pan de arroz, empanada de queso; Bebidas: café, té Windsor, "
    "café con leche / capuchino) y Pack Almuerzo-Bufet (Platos principales: majadito, keperí al horno, lechón, lengua picante; "
    "Pastas: Victoria, Lazzaroni, Famosa; Bebidas típicas: somó, limonada, chicha, tamarindo, mocochinchi). "
    "Publicidad digital mediante Facebook, Instagram, WhatsApp y página web con menú online y cotizaciones. "
    "Transporte y logística propia con camioneta utilitaria y furgón isotérmico para cadena de frío y calor, contenedores térmicos/"
    "conservadoras, cajas de catering y estiba segura antiderrames, carritos y rampas de carga/descarga rápida, planificación GPS "
    "de rutas/horarios y logística inversa de retorno (recogida de ollas, termos y vajilla). "
    "Cumplimiento legal integral: registro sanitario SENASAG / Alcaldía, licencia de funcionamiento y normas de higiene y manipulación."
)


def get_camba_catering_factors() -> list[FactorItem]:
    """14 factores exactos (1-3 PESTA, 4-7 5 F. Porter, 8-14 Cadena de Valor) basados en la foto del proyecto."""
    return [
        # --- PESTA (1 a 3: Externo, O o A) ---
        FactorItem(
            numero=1,
            descripcion=(
                "Crecimiento sostenido del mercado de eventos sociales (bodas y graduaciones) en Santa Cruz "
                "con alta demanda cultural por gastronomía tradicional camba auténtica."
            ),
            analisis="Externo",
            impacto="Alto",
            herramienta="PESTA",
            foda="O",
            justificacion=(
                "Factor sociocultural favorable que impulsa el ticket promedio en celebraciones familiares y "
                "promociones estudiantiles que buscan identidad culinaria cruceña."
            ),
        ),
        FactorItem(
            numero=2,
            descripcion=(
                "Exigencia rigurosa de permisos y normativas sanitarias: registro sanitario (SENASAG / Alcaldía), "
                "licencia de funcionamiento municipal y fiscalización de higiene y manipulación de alimentos."
            ),
            analisis="Externo",
            impacto="Alto",
            herramienta="PESTA",
            foda="A",
            justificacion=(
                "Cualquier incumplimiento legal o sanitario expone el negocio a clausuras, multas o pérdida "
                "inmediata de confianza en eventos masivos."
            ),
        ),
        FactorItem(
            numero=3,
            descripcion=(
                "Expansión del uso de redes sociales (Facebook, Instagram, WhatsApp) y portales web para comparar "
                "menús online y solicitar cotizaciones inmediatas de catering."
            ),
            analisis="Externo",
            impacto="Medio",
            herramienta="PESTA",
            foda="O",
            justificacion=(
                "Tendencia tecnológica positiva que reduce el costo de adquisición de clientes, aunque exige "
                "respuesta comercial ágil y contenido visual atractivo."
            ),
        ),
        # --- 5 Fuerzas de Porter (4 a 7: Externo, O o A) ---
        FactorItem(
            numero=4,
            descripcion=(
                "Alta rivalidad de servicios de catering informales y cocinas particulares en Santa Cruz que compiten "
                "con precios bajos en bodas y graduaciones sin cumplir cadena térmica ni formalidad sanitaria."
            ),
            analisis="Externo",
            impacto="Alto",
            herramienta="5 F. Porter",
            foda="A",
            justificacion=(
                "La competencia informal presiona los márgenes del mercado y obliga a justificar claramente el valor "
                "de un servicio formal, seguro y puntual."
            ),
        ),
        FactorItem(
            numero=5,
            descripcion=(
                "Alto poder de negociación de clientes de eventos (novios, familias y comités de graduación) que exigen "
                "puntualidad estricta, temperatura perfecta, variedad de menús y precios cerrados por invitado."
            ),
            analisis="Externo",
            impacto="Alto",
            herramienta="5 F. Porter",
            foda="A",
            justificacion=(
                "Al tratarse de eventos irrepetibles, los compradores comparan múltiples cotizaciones y penalizan "
                "severamente retrasos o variaciones de calidad."
            ),
        ),
        FactorItem(
            numero=6,
            descripcion=(
                "Brecha de oferta profesional que combine packs integrales de desayuno típico camba (horneados y café/té) "
                "y almuerzo-bufet tradicional con entrega logística llave en mano."
            ),
            analisis="Externo",
            impacto="Alto",
            herramienta="5 F. Porter",
            foda="O",
            justificacion=(
                "Pocos competidores integran ambos momentos del evento (desayuno y bufet principal) bajo un mismo "
                "estándar profesional de catering tradicional."
            ),
        ),
        FactorItem(
            numero=7,
            descripcion=(
                "Fluctuación estacional en el poder de negociación y precios de proveedores de carnes (res y cerdo), "
                "pastas (Victoria, Lazzaroni, Famosa) e insumos regionales (queso, almidón, maíz para somó)."
            ),
            analisis="Externo",
            impacto="Medio",
            herramienta="5 F. Porter",
            foda="A",
            justificacion=(
                "Afecta el costo unitario por plato en temporadas altas, aunque puede mitigarse con compras "
                "programadas y contratos mayoristas."
            ),
        ),
        # --- Cadena de Valor (8 a 14: Interno, F o D) ---
        FactorItem(
            numero=8,
            descripcion=(
                "Infraestructura de transporte y carga especializada: camioneta utilitaria y furgón isotérmico para "
                "cadena de frío y calor, contenedores térmicos/conservadoras, cajas de estiba antiderrames y carritos/rampas."
            ),
            analisis="Interno",
            impacto="Alto",
            herramienta="Cadena de Valor",
            foda="F",
            justificacion=(
                "Garantiza que platos calientes y bebidas frías lleguen intactos al salón del evento, diferenciando "
                "radicalmente la operación frente a traslados improvisados."
            ),
        ),
        FactorItem(
            numero=9,
            descripcion=(
                "Portafolio gastronómico tradicional camba estructurado en dos líneas claras: Pack Desayuno (cuñapé, "
                "pan de arroz, empanada de queso, café, té Windsor, capuchino) y Pack Almuerzo-Bufet (majadito, keperí "
                "al horno, lechón, lengua picante, pastas y refrescos: somó, limonada, chicha, tamarindo, mocochinchi)."
            ),
            analisis="Interno",
            impacto="Alto",
            herramienta="Cadena de Valor",
            foda="F",
            justificacion=(
                "Oferta altamente reconocible y adaptable que cubre jornadas completas de bodas y graduaciones con "
                "sabores auténticos de alta aceptación local."
            ),
        ),
        FactorItem(
            numero=10,
            descripcion=(
                "Operación logística disciplinada con planificación de rutas y horarios por GPS para puntualidad en eventos "
                "y sistema formal de logística de retorno (recogida de ollas, termos y vajilla)."
            ),
            analisis="Interno",
            impacto="Alto",
            herramienta="Cadena de Valor",
            foda="F",
            justificacion=(
                "Resuelve dos puntos críticos del cliente: llegar exactamente a la hora pactada y retirar todo el "
                "menaje post-evento sin carga operativa para los anfitriones."
            ),
        ),
        FactorItem(
            numero=11,
            descripcion=(
                "Formalización integral desde el diseño del negocio con cumplimiento de registro sanitario "
                "(SENASAG / Alcaldía), licencia de funcionamiento y protocolos certificados de higiene y manipulación."
            ),
            analisis="Interno",
            impacto="Alto",
            herramienta="Cadena de Valor",
            foda="F",
            justificacion=(
                "Convierte un requisito regulatorio en una ventaja competitiva verificable que da tranquilidad legal "
                "y sanitaria a salones de eventos y familias."
            ),
        ),
        FactorItem(
            numero=12,
            descripcion=(
                "Alta inversión inicial en furgón isotérmico, contenedores térmicos y vajilla profesional, lo que limita "
                "la capacidad de atender múltiples eventos masivos simultáneos en fines de semana pico."
            ),
            analisis="Interno",
            impacto="Alto",
            herramienta="Cadena de Valor",
            foda="D",
            justificacion=(
                "Restringe el volumen máximo por fecha en temporada alta de graduaciones y bodas si no se planifican "
                "turnos y alianzas de apoyo."
            ),
        ),
        FactorItem(
            numero=13,
            descripcion=(
                "Reconocimiento de marca inicial aún en consolidación en canales digitales (Facebook, Instagram, WhatsApp "
                "y sitio web de cotizaciones) frente a caterings con mayor antigüedad."
            ),
            analisis="Interno",
            impacto="Medio",
            herramienta="Cadena de Valor",
            foda="D",
            justificacion=(
                "Requiere inversión constante en prueba social, fotografías reales de eventos y demostraciones "
                "gastronómicas, aunque es corregible en el corto plazo."
            ),
        ),
        FactorItem(
            numero=14,
            descripcion=(
                "Carga operativa manual en la limpieza, inventario y trazabilidad de retorno de ollas, termos y vajilla "
                "entre eventos consecutivos."
            ),
            analisis="Interno",
            impacto="Bajo",
            herramienta="Cadena de Valor",
            foda="D",
            justificacion=(
                "Impacto controlado mediante listas de verificación estandarizadas y codificación de cajas de catering."
            ),
        ),
    ]


def get_camba_catering_strategies() -> list[StrategyItem]:
    """Estrategias del cuadrante ganador FA (MAX-MIN = 7 puntos) usando SOLO factores Alto de F y A."""
    return [
        StrategyItem(
            codigo="FA1",
            nombre_estrategia="Diferenciación por Sello Sanitario y Cadena Térmica Certificada",
            factores_cruzados=[8, 11, 2, 4],
            accion_concreta=(
                "Posicionar el registro sanitario SENASAG/Alcaldía, la licencia de funcionamiento y el transporte en "
                "furgón isotérmico con contenedores térmicos y estiba segura antiderrames como el argumento central de "
                "venta frente a caterings informales. Incluir certificados sanitarios vigentes y evidencia visual de la "
                "cadena de frío/calor en cada cotización digital y convenio con salones de bodas y graduaciones."
            ),
        ),
        StrategyItem(
            codigo="FA2",
            nombre_estrategia="Packs Modulares Tradicionales 'Precio Cerrado' para Bodas y Graduaciones",
            factores_cruzados=[9, 4, 5],
            accion_concreta=(
                "Empaquetar el portafolio gastronómico en combos claros y personalizables por invitado —Pack Desayuno "
                "(cuñapé, pan de arroz, empanada de queso, café, té Windsor y capuchino) y Pack Almuerzo-Bufet "
                "(majadito, keperí al horno, lechón, lengua picante, pastas Victoria/Lazzaroni/Famosa y refrescos "
                "típicos: somó, limonada, chicha, tamarindo y mocochinchi)— con menú online y cotizador transparente "
                "para neutralizar el regateo y superar la competencia por precio."
            ),
        ),
        StrategyItem(
            codigo="FA3",
            nombre_estrategia="Garantía Contractual de Puntualidad GPS y Servicio Llave en Mano con Retorno",
            factores_cruzados=[8, 10, 5],
            accion_concreta=(
                "Ofrecer un compromiso formal de entrega puntual respaldado por planificación de rutas GPS, descarga "
                "rápida con carritos y rampas en el local del evento, y logística inversa programada para la recogida "
                "de ollas, termos y vajilla al finalizar la celebración, eliminando el estrés operativo de novios y "
                "comités de graduación."
            ),
        ),
        StrategyItem(
            codigo="FA4",
            nombre_estrategia="Blindaje Operativo de Inocuidad y Degustación Previa para Eventos Exigentes",
            factores_cruzados=[9, 11, 2, 5],
            accion_concreta=(
                "Estandarizar fichas técnicas de manipulación higiénica por plato típico y ofrecer sesiones breves de "
                "degustación guiada para contratos de bodas y graduaciones, validando sabor tradicional, control "
                "térmico y cumplimiento normativo SENASAG antes de la firma del contrato."
            ),
        ),
    ]


def get_camba_catering_canvas() -> BusinessModelCanvas:
    """Business Model Canvas de 9 bloques 100% trazable a las estrategias FA1-FA4 y factores Alto."""
    return BusinessModelCanvas(
        segmentos_clientes=[
            CanvasItem(
                punto=(
                    "Parejas y familias organizadoras de bodas en Santa Cruz que buscan comida tradicional camba "
                    "auténtica con garantía sanitaria y puntualidad sin riesgos."
                ),
                trazabilidad=["FA1", "FA2", "FA3", "A#5"],
            ),
            CanvasItem(
                punto=(
                    "Comités de padres y promociones de graduaciones escolares y universitarias que requieren "
                    "packs completos de desayuno y almuerzo-bufet a precio cerrado por invitado."
                ),
                trazabilidad=["FA2", "FA4", "F#9", "A#5"],
            ),
            CanvasItem(
                punto=(
                    "Organizadores de eventos (wedding planners) y salones de recepción que exigen proveedores "
                    "formales con registro SENASAG/Alcaldía y logística profesional de descarga y retorno."
                ),
                trazabilidad=["FA1", "FA3", "F#11", "A#2"],
            ),
        ],
        propuesta_valor=[
            CanvasItem(
                punto=(
                    "Auténtica gastronomía tradicional camba en dos formatos modulares: Pack Desayuno (cuñapé, pan de "
                    "arroz, empanada de queso, café, té Windsor, capuchino) y Pack Almuerzo-Bufet (majadito, keperí "
                    "al horno, lechón, lengua picante, pastas y refrescos típicos: somó, limonada, chicha, tamarindo, mocochinchi)."
                ),
                trazabilidad=["FA2", "F#9"],
            ),
            CanvasItem(
                punto=(
                    "Cadena térmica garantizada de principio a fin mediante furgón isotérmico, contenedores térmicos "
                    "y cajas de estiba segura antiderrames (comida caliente y bebidas frías exactas al servir)."
                ),
                trazabilidad=["FA1", "F#8", "A#4"],
            ),
            CanvasItem(
                punto=(
                    "Respaldo legal e inocuidad certificada (registro sanitario SENASAG / Alcaldía, licencia de "
                    "funcionamiento y protocolos estrictos de manipulación) que elimina riesgos frente a informales."
                ),
                trazabilidad=["FA1", "FA4", "F#11", "A#2"],
            ),
            CanvasItem(
                punto=(
                    "Servicio integral llave en mano: puntualidad verificada por GPS, descarga rápida con carritos/rampas "
                    "y logística de retorno con recogida completa de ollas, termos y vajilla."
                ),
                trazabilidad=["FA3", "F#10", "A#5"],
            ),
        ],
        canales=[
            CanvasItem(
                punto=(
                    "Página web corporativa con menú online interactivo (Pack Desayuno y Pack Almuerzo-Bufet), "
                    "cotizador rápido por cantidad de invitados y visualización de certificados sanitarios."
                ),
                trazabilidad=["FA1", "FA2", "A#5"],
            ),
            CanvasItem(
                punto=(
                    "Redes sociales activas (Facebook e Instagram) con videos de cocina tradicional, flota isotérmica "
                    "y testimonios reales de bodas y graduaciones atendidas."
                ),
                trazabilidad=["FA1", "FA2", "A#4"],
            ),
            CanvasItem(
                punto=(
                    "Atención comercial directa por WhatsApp Business para cotizaciones inmediatas, envío de packs "
                    "y confirmación de ruta GPS el día del evento."
                ),
                trazabilidad=["FA2", "FA3", "F#10"],
            ),
            CanvasItem(
                punto=(
                    "Flota propia de entrega (camioneta utilitaria y furgón isotérmico rotulados) actuando como "
                    "canal logístico y vitrina móvil de confianza en cada salón."
                ),
                trazabilidad=["FA1", "FA3", "F#8"],
            ),
        ],
        relacion_clientes=[
            CanvasItem(
                punto=(
                    "Asesoría personalizada de menú y sesiones de degustación previa para bodas y graduaciones "
                    "de gran volumen antes del cierre de contrato."
                ),
                trazabilidad=["FA4", "F#9", "A#5"],
            ),
            CanvasItem(
                punto=(
                    "Seguimiento transparente por WhatsApp el día del evento con alertas de salida, ruta GPS "
                    "y confirmación horaria de entrega y recojo posterior."
                ),
                trazabilidad=["FA3", "F#10", "A#5"],
            ),
            CanvasItem(
                punto=(
                    "Contratos claros con respaldo sanitario SENASAG y garantía de servicio post-evento (retiro "
                    "puntual de menaje y encuesta de satisfacción para generar referidos)."
                ),
                trazabilidad=["FA1", "FA3", "F#11", "A#2"],
            ),
        ],
        fuentes_ingresos=[
            CanvasItem(
                punto=(
                    "Venta de Pack Almuerzo-Bufet Tradicional Camba tarifado por invitado con escala por volumen "
                    "(bodas y graduaciones), incluyendo plato principal, pastas y bebidas típicas."
                ),
                trazabilidad=["FA2", "F#9", "A#5"],
            ),
            CanvasItem(
                punto=(
                    "Venta de Pack Desayuno Típico (horneados cruceños y bebidas calientes) como servicio independiente "
                    "o complemento matutino/trasnoche de eventos sociales."
                ),
                trazabilidad=["FA2", "F#9"],
            ),
            CanvasItem(
                punto=(
                    "Paquetes combinados 'Evento Completo' (Desayuno + Almuerzo-Bufet + servicio de vajilla, termos "
                    "y logística de retorno incluida) con reserva del 50 % por adelantado."
                ),
                trazabilidad=["FA2", "FA3", "F#10"],
            ),
            CanvasItem(
                punto=(
                    "Servicios adicionales de valor agregado: estaciones extra de refrescos típicos (somó, chicha, "
                    "mocochinchi), menaje premium y extensión de horario de recojo."
                ),
                trazabilidad=["FA2", "FA4", "F#9"],
            ),
        ],
        recursos_clave=[
            CanvasItem(
                punto=(
                    "Flota especializada: camioneta utilitaria y furgón isotérmico equipado para preservar cadena "
                    "de frío y calor en traslados urbanos y periurbanos."
                ),
                trazabilidad=["FA1", "FA3", "F#8"],
            ),
            CanvasItem(
                punto=(
                    "Equipamiento profesional de catering: contenedores térmicos, conservadoras, cajas de estiba "
                    "antiderrames, ollas industriales, termos, vajilla, carritos y rampas."
                ),
                trazabilidad=["FA1", "FA3", "F#8", "F#10"],
            ),
            CanvasItem(
                punto=(
                    "Habilitaciones legales vigentes: registro sanitario (SENASAG / Alcaldía), licencia de "
                    "funcionamiento y manuales estandarizados de higiene y manipulación."
                ),
                trazabilidad=["FA1", "FA4", "F#11", "A#2"],
            ),
            CanvasItem(
                punto=(
                    "Recetario tradicional camba estandarizado, equipo culinario especializado y plataforma web/redes "
                    "con sistema de cotización y planificación GPS."
                ),
                trazabilidad=["FA2", "FA4", "F#9", "F#10"],
            ),
        ],
        actividades_clave=[
            CanvasItem(
                punto=(
                    "Producción gastronómica estandarizada bajo protocolos estrictos de higiene y control de "
                    "temperatura para horneados, platos principales, pastas y bebidas tradicionales."
                ),
                trazabilidad=["FA2", "FA4", "F#9", "F#11"],
            ),
            CanvasItem(
                punto=(
                    "Planificación logística de rutas y ventanas horarias por GPS, estiba segura antiderrames y "
                    "carga/descarga ágil con carritos y rampas en el lugar del evento."
                ),
                trazabilidad=["FA3", "F#8", "F#10"],
            ),
            CanvasItem(
                punto=(
                    "Gestión de logística inversa: programación de retorno, inventario, sanitización y almacenamiento "
                    "de ollas, termos y vajilla recuperada."
                ),
                trazabilidad=["FA3", "F#10", "F#11"],
            ),
            CanvasItem(
                punto=(
                    "Renovación y auditoría continua de permisos (SENASAG / Alcaldía) junto con campañas digitales "
                    "en Facebook, Instagram, WhatsApp y web que destaquen la formalidad sanitaria."
                ),
                trazabilidad=["FA1", "F#11", "A#2", "A#4"],
            ),
        ],
        socios_clave=[
            CanvasItem(
                punto=(
                    "Proveedores certificados de insumos tradicionales: frigoríficos (res y cerdo), distribuidores de "
                    "pastas (Victoria, Lazzaroni, Famosa), hornos artesanales y proveedores de té Windsor y frutas típicas."
                ),
                trazabilidad=["FA2", "FA4", "F#9", "F#11"],
            ),
            CanvasItem(
                punto=(
                    "Salones de eventos, quintas y wedding planners en Santa Cruz que recomiendan el servicio como "
                    "catering oficial con garantía sanitaria y puntualidad."
                ),
                trazabilidad=["FA1", "FA3", "A#4", "A#5"],
            ),
            CanvasItem(
                punto=(
                    "Entidades regulatorias y consultores de inocuidad (SENASAG, Alcaldía municipal y capacitadores "
                    "en manipulación de alimentos) para mantener certificaciones al día."
                ),
                trazabilidad=["FA1", "FA4", "F#11", "A#2"],
            ),
            CanvasItem(
                punto=(
                    "Talleres de mantenimiento de vehículos isotérmicos, proveedores de GPS y servicios de alquiler "
                    "de vajilla adicional para picos de bodas y graduaciones."
                ),
                trazabilidad=["FA3", "F#8", "F#10"],
            ),
        ],
        estructura_costos=[
            CanvasItem(
                punto=(
                    "Insumos alimentarios de alta calidad (carnes para keperí/lengua/lechón, ingredientes de majadito, "
                    "horneados típicos, pastas Victoria/Lazzaroni/Famosa, café, té Windsor y frutas para bebidas)."
                ),
                trazabilidad=["FA2", "FA4", "F#9"],
            ),
            CanvasItem(
                punto=(
                    "Operación y mantenimiento de flota (combustible, mantenimiento de camioneta y furgón isotérmico, "
                    "licencias GPS y reposición de contenedores térmicos, cajas y vajilla)."
                ),
                trazabilidad=["FA1", "FA3", "F#8", "F#10"],
            ),
            CanvasItem(
                punto=(
                    "Costos de cumplimiento formal: tasas y renovaciones de registro sanitario SENASAG/Alcaldía, "
                    "licencia de funcionamiento, indumentaria higiénica y controles de inocuidad."
                ),
                trazabilidad=["FA1", "FA4", "F#11", "A#2"],
            ),
            CanvasItem(
                punto=(
                    "Personal de cocina, ayudantes de carga/descarga logística y pauta publicitaria digital "
                    "(Facebook, Instagram, WhatsApp y mantenimiento de página web de cotizaciones)."
                ),
                trazabilidad=["FA2", "FA3", "A#4", "A#5"],
            ),
        ],
    )


def build_camba_catering_seed_project() -> dict:
    """
    Construye el proyecto semilla completo pasando los 14 factores reales por el
    motor determinista puro `evaluate_strategic_quadrant` para garantizar exactitud matemática.
    """
    factors = get_camba_catering_factors()
    decision = evaluate_strategic_quadrant(factors)
    strategies = get_camba_catering_strategies()
    canvas = get_camba_catering_canvas()

    return {
        "tema_negocio": CAMBA_TEMA_NEGOCIO,
        "contexto_adicional": CAMBA_CONTEXTO_ADICIONAL,
        "status": "completed",
        "is_seed": True,
        "factores_json": [f.model_dump() for f in factors],
        "decision_json": decision.model_dump(),
        "estrategias_json": [s.model_dump() for s in strategies],
        "canvas_json": canvas.model_dump(),
    }
