---
marp: true
theme: default
class: invert
backgroundColor: black
color: white

style: |
  section.pratique { font-size: 22px; }
  section.pratique h1 { font-size: 38px; margin: 0 0 0.3em 0; }
  section.pratique p, section.pratique ul { max-width: 58%; margin: 0.4em 0; }
  section.pratique li { margin-bottom: 0.1em; }
  section.pratique p:nth-of-type(1) {
    position: absolute; right: 50px; top: 122px;
    width: 38%; max-width: none; margin: 0; text-align: center; }
  section.pratique p:nth-of-type(1) img {
    max-width: 100%; max-height: 385px; width: auto; height: auto; }
  section.pratique p:last-of-type {
    position: absolute; right: 50px; bottom: 50px;
    width: 38%; max-width: none; margin: 0; }
---

# Cours 9


![](../illu_mod_num_s.png)

---

# Objectifs du cours

- Illustration d'un champ complexe d'advection
- Problème d'advection-diffusion-réaction en 2D
- Advection non uniforme
- Discrétisation du terme d'advection en 2D (cas général, avec des masques)
- Discrétisation du terme de réaction
- Conditions de stabilité


---

# Champ de vitesse 2D complexe / non uniforme

Ici le champ de vitesse $(V_x,V_y)$ peut varier en espace (ici un courant marin):

![width:350px](./fig/complex-current.png)

Il sera nécessaire que `Vx` ait une taille `(ny,nx-1)` (et `Vy` ait une taille `(ny-1,nx)`), puisque `Vx` multiplie $\frac{\partial C}{\partial x}$ dans le terme de mise à jour (rappel):

```python
dCdta_xn = - Vx * (C[:,1:] - C[:,:-1]) / dx  # taille (ny,nx-1)
C[:,:-1] += dt * dCdta_xn      
```

---

# Définition du champ de vitesse 2D

La figure précédente représente un courant marin avec une vitesse constante orienté selon un angle $\theta$ qui change linéairement de 0° en haut à 180° en bas:

$$
\begin{aligned}
V_x &= \phantom{-}\cos \left( \theta \right) \, V, \\
V_y &= -\sin \left( \theta \right) \, V.
\end{aligned}
$$

Voilà le code qui permet de définir les champs de vitesses en Python:

```python
V = 1                                # m/s

X, Y = np.meshgrid(x, y)
theta = np.radians((1 - Y / np.max(Y)) * 180)    # angle en degre, taille (ny,nx)

# Vx vit ENTRE les colonnes : on moyenne selon les colonnes
Vx =  np.cos((theta[:, 1:]+theta[:, :-1]) / 2) * V # taille (ny,nx-1)
# Vy vit ENTRE les lignes : on moyenne selon les lignes
Vy = -np.sin((theta[1:, :]+theta[:-1, :]) / 2) * V # taille (ny-1,nx)
```

---

# Construction de l'angle $\theta$

![width:1150px](./fig/theta_s9.svg)

---

# Équation d'advection-diffusion-réaction 2D

En ajoutant un dernier terme de réaction aux équations d'advection-diffusion, nous introduisons un terme qui contrôle la dégradation :

$$ \frac{\partial C}{\partial t} = -\frac{\partial q_x}{\partial x} -\frac{\partial q_y}{\partial y} - V_x \frac{\partial C}{\partial x} - V_y \frac{\partial C}{\partial y}\ - \gamma C, $$

$$
q_x = - D \frac{\partial C}{\partial x} \: ; \: \: q_y = - D \frac{\partial C}{\partial y}
$$

où $\gamma$ est une constante de dégradation.


Comme avant, nous traiterons les termes d'advection, de diffusion et de réaction indépendamment pour les résoudre en appliquant la méthode de splitting.

---

# Traitement de l'advection non uniforme

On construit un schéma numérique qui permette d'adapter la direction du flux d'advection en fonction du signe des vitesses en $x$ et $y$: 

```python
dCdta_xn = - Vx * (Vx < 0) * (C[:,1:] - C[:,:-1]) / dx  # taille (ny,nx-1)
C[:,:-1] += dt * dCdta_xn                               # taille (ny,nx-1)

dCdta_xp = - Vx * (Vx > 0) * (C[:,1:] - C[:,:-1]) / dx  # taille (ny,nx-1)
C[:,1:]  += dt * dCdta_xp                               # taille (ny,nx-1)
```
où les **masques** `Vx < 0` et `Vx > 0` (vus au cours 8) sont expliqués au slide suivant. 

On fait la même chose dans la direction $y$ en travaillant selon l'axe 0 avec `Vy`, `dCdta_yn`, `dCdta_yp`, `dy` à la place de `Vx`, `dCdta_xn`, `dCdta_xp`, `dx`.

---

# Les masques `Vx < 0` et `Vx > 0`

**Masque** (cours 8) : comparaison sur toute une matrice → agir sur une partie seulement. `Vx < 0`, `Vx > 0`, `Vx == 0` ont la taille de `Vx` : 1 où la condition est vraie, 0 sinon.

![width:1150px](./fig/matrices_booleens_s9.svg)

`True` / `False` comptent comme `1` / `0`.

---

# Masque: imposer une valeur dans une zone

![height:600px](./fig/masque_zone_s9.svg)

---

# Discrétisation du terme de réaction

Comme en 1D, le terme de réaction ne pose aucun problème puisqu'il ne fait intervenir aucune dérivée, la mise à jour s'applique sur toute la matrice:

```python
dCdt_r = - gamma * C
C += dt*dCdt_r
```

---

# Condition de stabilité

Comme au cours 8, mais le champ de vitesse n'étant plus uniforme, c'est **la vitesse maximale** qui impose la contrainte d'advection:

$$ dt_\mathrm{diff} = \frac{\min(dx,dy)^2}{4.1 \times D}, \qquad
dt_\mathrm{adv} = \min \left( \frac{dx}{2.1 \times \max|V_x|} , \frac{dy}{2.1 \times \max|V_y|} \right)$$

$$ dt = \min \left( dt_\mathrm{max}, \ dt_\mathrm{diff}, \ dt_\mathrm{adv} \right)$$

```python
dt_diff = min(dx, dy)**2 / (4.1 * D)
dt_adv  = min(dx / (2.1 * np.max(np.abs(Vx))), dy / (2.1 * np.max(np.abs(Vy))))
dt      = min(dt_max, dt_diff, dt_adv)
```

---

<!-- _class: invert pratique -->

# La séance pratique

![](../09_exercice/fig/ex_2.png)

**Que veut-on modéliser ?** — un panache de polluant dans un lac, parcouru par un courant qui change d'un point à l'autre.

**Ce qui est nouveau**
- des vitesses **non uniformes** : le sens du décentrage change selon l'endroit
- les tailles décalées `(ny, nx-1)` et `(ny-1, nx)`
- les **masques booléens** `Vx > 0` et `Vx < 0`, pour traiter les deux cas d'un coup
- un terme de **réaction** : le polluant se dégrade

**L'exercice** — comparer la forme du panache sous un courant uniforme, puis sous un courant qui s'inverse en cours de route.

**Le tutoriel** — l'advection 2D à vitesse non uniforme, et les masques booléens.

---

# Définir le champ de vitesse en deux morceaux

![width:1150px](./fig/vitesses_ex9_s9.svg)
