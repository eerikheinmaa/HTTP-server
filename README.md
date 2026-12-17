# Kohalik HTTP-server

Väike Python 3 HTTP/1.1 server, mis kuulab aadressil `127.0.0.1` ja serveerib faile kaustast `www`.

## Käivitamine

Ava terminal repo juurkaustas ja käivita:

```sh
python3 server.py 8080 www
```

Server kuulab nüüd aadressil `http://127.0.0.1:8080/`. Peatamiseks vajuta terminalis `Ctrl+C`.


## Käsitsi kontrollimine

Ava brauseris `http://127.0.0.1:8080/`. Avaleht peaks näitama autorite pilti ning link viib vormilehele. Vorm saadab nime aadressile `/form`; tühja välja saatmisel peab vastus ütlema „Nimi puudub“.

Kui `curl` on paigaldatud, saab terminalis kontrollida vastuseid:

```sh
# Avaleht (200 OK)
curl -i http://127.0.0.1:8080/

# Vormileht (200 OK)
curl -i http://127.0.0.1:8080/form.html

# Vorm koos nimega (200 OK)
curl -i --data-urlencode 'nimi=Jüri & <Kati>' http://127.0.0.1:8080/form

# Puuduv fail (404 Not Found)
curl -i http://127.0.0.1:8080/puudub.html

# POST muule aadressile (405 Method Not Allowed)
curl -i --data-urlencode 'nimi=Kati' http://127.0.0.1:8080/muu

# Toetamata meetod (501 Not Implemented)
curl -i -X PUT http://127.0.0.1:8080/form
```


## Funktsioonikutsete skeem

Server kasutab toimimiseks kümme meie kirjutatud funktsiooni järgneva skeemi järgi:

![Funktsioonide skeem](/diagram.png)


## Teadaolevad piirangud

- Server kuulab ainult kohalikul IPv4-aadressil `127.0.0.1`.
- Ühendusi teenindatakse ükshaaval ning iga ühenduse kohta töödeldakse üks päring; püsiühendusi ega samaaegseid kliente ei toetata.
- Toetatud on HTTP/1.1, GET staatiliste failide jaoks ja POST ainult aadressile `/form`. Muud meetodid annavad `501`; POST muule aadressile annab `405`.
- Tükeldatud päringukehi ei toetata; `Transfer-Encoding`-iga päring annab `501`.
- URL-i %-kodeeritud failiteid ei dekodeerita.
- HTML-, CSS-, PNG- ja JPEG-failidele määratakse eraldi sisutüüp; muud failid saadetakse tüübiga `application/octet-stream`.
- Koodis pole automaatset testikomplekti; ülal on käsitsi kontrollimise näited.
- Vigane pordiargument (näiteks mittetäisarv) ei saa praegu kasutajasõbralikku veateadet.
