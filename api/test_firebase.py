from firebase_config import database

# Écrire une donnée de test
test_ref = database.child("tests").child("connexion")

test_ref.set({
    "status": "success",
    "message": "Test Firebase MIoT"
})

print("Donnée écrite avec succès !")

# Lire la donnée
result = test_ref.get()

print("Donnée récupérée :", result)
