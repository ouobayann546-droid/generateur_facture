import random
salut=str(input("j ai besoin de ton nom pour mieux communiquer "))
print ("merci : ",salut)

dico = {'auteur':["yann","regios","koro salim"],'bibio':["yann un grand otaku", "regis un grand acteur X","koro salim un grand commercant"]}
#auteur=["yann","regios","koro salim" ]
#bibio=["yann un grand otaku", "regis un grand acteur X","koro salim un grand commercant"]
A=input("choississer un auteur ") 
if A==dico[auteur[0]]:
   print(bibio[0])
elif A==auteur[1] : 
   print(bibio[1])
elif A==auteur[2] : 
   print(bibio[2])

#ajouter un auteur 
rep=str(input ("voulez vous ajouter un auteur "))
if rep=="oui" or rep=="wi" :
    rep_auteur= str(input("veuillez entrez le nom de l'auteur"))
    auteur.append(rep_auteur)
    rep_biblio = str(input("veuillez entrez sa bibliogfraphie"))
    bibio.append(rep_biblio)

print(auteur,bibio)






