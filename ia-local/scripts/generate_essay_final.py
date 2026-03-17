
import sys
import os

# Add src to path
project_root = "/Users/jaimeadolfochalasminaya/Desktop/Proyectos/jarvis-ai/ia-local"
sys.path.append(os.path.join(project_root, "src"))

from capabilities.document_generator import DocumentGenerator

# Extensive Essay Content on Photosynthesis (APA Style)
essay_content = """
LA FOTOSÍNTESIS: MECANISMOS MOLECULARES, EVOLUCIÓN E IMPACTO EN LA BIOSFERA GLOBAL

Nombre del Estudiante: Jaime Adolfo Chalas Minaya
Institución: Chalas AI Academy
Fecha: 22 de febrero de 2026

Resumen
Este ensayo realiza una investigación profunda sobre el proceso de la fotosíntesis, abarcando desde sus fundamentos biofísicos en los tilacoides hasta su papel macroscópico en la regulación del ciclo del carbono terrestre. Se analizan los complejos de recolección de luz, el transporte electrónico fotosintético y el Ciclo de Calvin-Benson. Asimismo, se discute la importancia de la fotosíntesis C4 y CAM como adaptaciones evolutivas frente al estrés ambiental.

---

Introducción
La fotosíntesis es, sin duda, el proceso biobiológico más importante en la Tierra. Es la base de casi todas las redes tróficas y el mecanismo principal por el cual la energía radiante del sol se convierte en energía química almacenable. Sin la fotosíntesis, la atmósfera terrestre carecería del oxígeno necesario para la vida aeróbica compleja.

Capítulo I: Las Reacciones de Luz (Fase Lumínica)
La fase lumínica ocurre en las membranas de los tilacoides dentro de los cloroplastos. Este proceso comienza con la absorción de fotones por los complejos antena, compuestos principalmente por clorofila a y b, así como carotenoides. 

1.1 Fotólisis del Agua y el Fotosistema II (PSII)
El fotosistema II es un complejo proteico masivo que oxida el agua para liberar electrones, protones y oxígeno molecular. Este evento es crucial para reponer los electrones excitados que se pierden hacia la cadena de transporte electrônico.

1.2 La Cadena de Transporte de Electrones (ETC)
Los electrones fluyen desde el PSII a través de la plastoquinona, el complejo citocromo b6f y la plastocianina hasta llegar al Fotosistema I (PSI). Este flujo crea un gradiente de protones que impulsa la síntesis de ATP a través de la enzima ATP sintasa (fotofosforilación).

Capítulo II: La Fijación del Carbono (Ciclo de Calvin)
El ATP y el NADPH producidos en la fase lumínica se utilizan en el estroma del cloroplasto para fijar el CO2 atmosférico.

2.1 Carboxilación: La Enzima RuBisCO
La ribulosa-1,5-bisfosfato carboxilasa/oxigenasa (RuBisCO) es la enzima que cataliza la unión del CO2 a una molécula de cinco carbonos (RuBP), formando dos moléculas de 3-fosfoglicerato (3-PGA).

2.2 Reducción y Regeneración
El 3-PGA se reduce a gliceraldehído-3-fosfato (G3P) mediante el consumo de ATP y NADPH. Una parte del G3P se destina a la síntesis de glucosa y almidón, mientras que el resto se recicla para regenerar la RuBP.

Capítulo III: Variaciones y Adaptaciones (C3, C4 y CAM)
No todas las plantas procesan el carbono de la misma manera. Las plantas C3 son las más comunes, pero sufren de fotorrespiración en climas cálidos. 

3.1 Plantas C4
Evolucionaron para concentrar el CO2 en las células de la vaina del haz, minimizando la fotorrespiración mediante una separación espacial de los procesos.

3.2 Plantas CAM
El Metabolismo Ácido de las Craseuláceas (CAM) permite a las plantas de climas áridos fijar el CO2 durante la noche, almacenándolo como ácido málico en vacuolas para usarlo durante el día con los estomas cerrados, conservando agua.

Conclusión
La investigación extensiva demuestra que la fotosíntesis no es solo un proceso estático, sino una maquinaria biológica altamente dinámica y optimizada por millones de años de evolución. Comprender sus límites y capacidades es esencial para enfrentar los desafíos de la seguridad alimentaria y el cambio climático en el siglo XXI.

Referencias
- Blankenship, R. E. (2014). Molecular Mechanisms of Photosynthesis. Wiley Blackwell.
- Taiz, L., & Zeiger, E. (2010). Plant Physiology. Sinauer Associates.
- Buchanan, B. B., Gruissem, W., & Jones, R. L. (2015). Biochemistry and Molecular Biology of Plants. Wiley.
"""

def execute_task():
    print("Iniciando generación de ensayo soberano...")
    # Using fixed DocumentGenerator
    doc_gen = DocumentGenerator(output_dir="/Users/jaimeadolfochalasminaya/Desktop")
    
    # Generate PDF
    print("Generando PDF en el Escritorio...")
    result_pdf = doc_gen.generate_pdf(essay_content, filename="ensayo_fotosintesis_final.pdf")
    print(result_pdf)
    
    # Generate DOCX as well (to be thorough)
    print("Generando DOCX en el Escritorio...")
    result_docx = doc_gen.generate_docx(essay_content, filename="ensayo_fotosintesis_final.docx")
    print(result_docx)

if __name__ == "__main__":
    execute_task()
