import pandas as pd  
import numpy as np  
from scipy import stats   

#***********
#Prueba de la hipótesis del caso B
#***********

#1. Los datos
print ("Prueba de hipótesis del caso B")
print ("Estudiantes mayores de 20 años y préstamos de materiales físicos")
print ("----------------------------------------------")

archivo = input("Ingrese el nombre del archivo Excel (.xlsx):")

#Se leen solo dos clumnas de la hora de "Datos":
# columna C = edad del estudiante
# columna E = materiales físicos solicitados
# Los datos empienzan en la fila 11, por eso se saltan las 10 primera filas

datos = pd.read_excel(
    archivo,
    sheet_name="Datos",
    header=None,
    skiprows=10,
    usecols="C,E",
    names=["Edad", "Prestamos"]
)

#Se covierten los valores a números y se eliminian filas vaias o con texto
datos = datos.apply(pd.to_numeric, errors="coerce").dropna()

print("\nPrimeros datos de la muestra")
print(datos.head())
print(f"Registros leídos: {len(datos)}  ")

# 2. Separar la población en dos grupos

mayores = datos [datos["Edad"]>20]["Prestamos"].dropna()
menores = datos [datos["Edad"]<= 20]["Prestamos"].dropna()

# 3. Nivel de significacncia
alfa = 0.05

# 4. Calcular estadísticas descriptivas

media_mayores = mayores.mean()
media_menores = menores.mean()

total_mayores = mayores.sum()
total_menores = menores.sum()

cantidad_mayores = len(mayores)
cantidad_menores = len(menores)

print("\nESTADISTICAS DESCRIPTIVAS")
print("************************************************")
print(f"Estudiantes mayores de 20 años:{cantidad_mayores}")
print(f"Estudiantes de 20 años o menos:{cantidad_menores}")

print(f"Promedio de prestamos mayores de 20 años:{media_mayores:.4f}")
print(f"Promedio de prestamos de 20 años o menos:{media_menores:.4f}")

# Los totales son solo descriptivos: el frupo de mas de 20 tiene muchos mas
# estudiantes, por lo que su total sera mayor aunque el promedio sea igual.
# La decisión se toma con los promedios (prueva t), no con los totales.
print(f"Total de prestamos a mayores de 20 años:{total_mayores}")
print(f"Total de prestamos a 20 años o menos:{total_menores}")

# 5. Formular las hipótesis
#
# H0: La media de prestamos de estudiantes
#mayores de 20 años es menor o igual a la de
# estudiantes de 20 años o menos
#
# H1: La media de prestamos de estudiantes
# meyores de 20 años es superior a la de 
# estudiantes de 20 años o menos

# 6. Verificar que existan suficientes datos

if cantidad_mayores < 2 or cantidad_menores < 2:
    print("\nNo hay suficientes datos para realizar la prueba.")

else:

    # 7. Prueba de normalidad Shapiro-Wilk
    # Se utiliza una muestra de máximo 5000 datos

    muestra_mayores = mayores.sample(
        n=min(len(mayores), 5000),
        random_state=42
    )

    muestra_menores = menores.sample(
        n=min(len(menores), 5000),
        random_state=42
    )

    shapiro_mayores = stats.shapiro(muestra_mayores)
    shapiro_menores = stats.shapiro(muestra_menores)

    print("\nPRUEBA DE NORMALIDAD")
    print("*******************************************")
    print(f"Shapiro-Wilk mayores de 20 años: p= {shapiro_mayores.pvalue: 6f} ")
    print(f"Shapiro-Wilk 20 o menos: p= {shapiro_menores.pvalue: 6f}")
    # Los prestamos son conteos enteros, por lo que Shapiro suele dar p muy
    # pequeño con muestras grandes. Aún así, con grupos de miles de datos la
    # media muestral se aproxíma a una normal (teorema del límite central),
    # y la prueba t de Welch sigue siendo adecuada
    print("Nota: con muestras grandes, Shapiro detecta desviaciones mínimas;")
    print("la prueba t de Welch es robusta por el teorema del límite central.")

    # 8. Seleccionar estadístico de prueba
    # Prueba t de Welch para dos muestras independientes
    # Hipótesis alternativa: media mayores > media menores

    resultado = stats.ttest_ind(
        mayores,
        menores,
        equal_var=False,
        alternative="greater"
    )

    estadistico = resultado.statistic
    valor_p = resultado.pvalue

    # Prueba de Levane: H0 = las varianzas de los dos grupos son iguales.
    # Es informativa: la t de Welch no exige igualdad de varianza
    levene = stats.levene(mayores, menores, center="median")
    print(f"Levene (igualdad de varianza): p = {levene.pvalue: .6f}")

    # 9. Grados de libertad aproximados de Welch

    var1= mayores.var(ddof=1)
    var2= menores.var(ddof=1)

    n1= len(mayores)
    n2= len(menores)

    grados_libertad = (
        (var1/n1 + var2/n2)**2
        /
        (
            (var1/n1)**2/(n1-1)
                +
        (var2/n2)**2/(n2-1)   
         )
    )

    # Valor crítico y regiòn de rechazo (cola derecha)
    t_critico = stats.t.ppf(1 - alfa, grados_libertad)

    # Complemento no parametrico (no exige normalidad)
    mann_whitney = stats.mannwhitneyu(
        mayores,
        menores,
        alternative= "greater"
    )

    # 10. Decisión estadística

    print("\nRESULTADOS DE LA PRUEBA DE HIPÓTESIS")
    print("*******************************************")
    print(f"Nivel de significancia: {alfa}")
    print(f"Estadistico t: {estadistico: .6f}")
    print(f"Grados de libertad: {grados_libertad: .4f}")
    print(f"Valor p: {valor_p: .6f}")
    print(f"t critico (cola derecha): {t_critico: .4f}")
    print(f"Región de rechazo: t > {t_critico: .4f}")
    print(f"Mann Whitney (complemento): p = {mann_whitney.pvalue: .6f}")

    print("\nDECISION")
    print("********************************")

    if valor_p < alfa:
        print("Se RECHAZA la hipótesis nula (H0).")
        print(
            "Existe evidencia estadística suficiente"
            " para afirmar que los estudiantes mayores de 20 años"
            " realizan más préstamos en promedio"
        )
    else:
        print("NO SE RECHAZA la hipótesis nula (H0).")
        print(
            "No exíste evidencia estadística suficiente"
            " para afirmar que los estudiantes mayores de 20 años"
            " realizan más préstamos en promedio"
        )

    # 11. Conclusión general

    print("\nCONCLUSION GENERAL")
    print("********************************")

    print(f"Promedio de mayores de 20 años: {media_mayores: .2f}")
    print(f"Promedio de 20 años o menos: {media_menores: .2f}")
    print(f"Estadístico t = {estadistico: .4f}, valor p = {valor_p: .6f}\n")

    if valor_p < alfa:
        print(
            "Los resultados de la prueba t de Welch para muestras "
            "independientes muestran evidencia estadísticamente "
            "significativa para rechazar la hip[otesis nula al nivel "
            "de significancia del 5%. En consecuencia,puede afirmarse "
            "que los edutiantes mayores de 20 años solicitan, en "
            "promedio, una mayor cantidad de materiales físicos que los "
            "estudiantes de 20 años o menos. Este resultado respalda el "
            "supuesto planteado inicialemente por la persona "
            "investigadora y sugiere que la edad constituye un factor"
            "asociado con el uso del servicio de préstamos de materiales "
            "físicos" 
        )
    else: 
        print(
            "Los resultados obtenidos no proporcionan evidencia "
            "estadísticamente suficiente para rechazar la hipótesis "
            "nula. Por lo tanto, no puede concluirse que los "
            "estudiantes mayores de 20 años soliciten una contidad "
            "significativamente mayor de materiales físicos en "
            "comparación con los estudianyes de 20 años o menos"
        )

    print("*********************************************")
    print("FIN DEL ANÁLISIS")
    



    
    



