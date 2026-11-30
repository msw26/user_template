---
name: tf-docs-check
description: Sprawdza dokumentację Azure Resource Manager dla konkretnego zasobu i argumentu, weryfikuje dostępność atrybutu w ustalonej wersji providera.
---

## Instrukcje

1. **Pobranie od użytkownika parametrów**
   - Zapytaj o typ zasobu AzureRM (np. `azurerm_virtual_machine`, `azurerm_storage_account`)
   - Zapytaj o nazwę argumentu do sprawdzenia (np. `size`, `account_tier`, `location`)

2. **Ustalenie wersji providera**
   - Spróbuj wczytać `.terraform.lock.hcl` (jeśli istnieje w katalogu roboczym)
   - Wyciągnij linię zawierającą `version` dla providera `hashicorp/azurerm`
   - Jeśli plik nie istnieje lub brak wersji, zanotuj: "brak pliku .terraform.lock.hcl, sprawdzana będzie najnowsza dokumentacja"

3. **Budowanie i otwarcie URL dokumentacji**
   - URL: `https://registry.terraform.io/providers/hashicorp/azurerm/<VERSION>/docs/resources/<RESOURCE_TYPE>`
   - Gdzie: `<VERSION>` = wersja z lock file (jeśli istnieje) lub puste dla najnowszej
   - Gdzie: `<RESOURCE_TYPE>` = typ zasobu w formacie snake_case
   - Otwórz stronę za pomocą Playwright via `runPlaywrightCode`

4. **Przeszukanie dokumentacji**
   - Czekaj na załadowanie strony (~3-5 sekund)
   - Poszukaj argumentu w sekcji "Arguments Reference" lub "Argument Reference"
   - Przeszukaj cały tekst strony (`page.textContent()`)
   - Zwróć uwagę na sekcję ze argumentami (zazwyczaj po nagłówku "Arguments Reference")

5. **Zwrócenie wyniku w jednym z trzech stanów**

   **ZNALEZIONO:**
   - Argument znaleziono w dokumentacji dla sprawdzonej wersji
   - Format: `Status: ZNALEZIONO | URL: <URL> | Wersja: <VERSION> | Uzasadnienie: Argument "<ARG>" znaleziony w sekcji Arguments Reference`

   **NIE ZNALEZIONO W SPRAWDZONEJ WERSJI:**
   - Argument nie istnieje w dokumentacji dla ustalonej wersji
   - Format: `Status: NIE ZNALEZIONO | URL: <URL> | Wersja: <VERSION> | Uzasadnienie: Argument "<ARG>" nie znaleziony w dokumentacji dla wersji <VERSION>`

   **NIE ZWERYFIKOWANO:**
   - Nie udało się otworzyć/przeszukać strony (timeout, błąd HTTP, nie można załadować zawartości)
   - Format: `Status: NIE ZWERYFIKOWANO | URL: <URL> | Wersja: <VERSION lub 'brak'> | Uzasadnienie: <POWÓD - np. timeout, 404, brak dostępu>`

6. **Zakończenie**
   - Nie modyfikuj plików `.tf`
   - Nie uruchamiaj żadnych poleceń Terraform
   - Wyświetl wynik w standardowym formacie (patrz punkt 5)
   - Koniec procedury po wyświetleniu wyniku

## Przykład sesji

**Użytkownik:** "Sprawdź argument 'size' zasobu 'azurerm_virtual_machine'"

**Skill:**
```
Ustalono wersję providera z .terraform.lock.hcl: 4.81.0
Otwieranie: https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/virtual_machine

Status: ZNALEZIONO
URL: https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/virtual_machine
Wersja: 4.81.0
Uzasadnienie: Argument "size" znaleziony w sekcji Arguments Reference.
```

**Użytkownik:** "Sprawdź argument 'fake_arg' zasobu 'azurerm_storage_account'"

**Skill:**
```
Ustalono wersję providera z .terraform.lock.hcl: 4.81.0
Otwieranie: https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/storage_account

Status: NIE ZNALEZIONO W SPRAWDZONEJ WERSJI
URL: https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/storage_account
Wersja: 4.81.0
Uzasadnienie: Argument "fake_arg" nie znaleziony w dokumentacji dla wersji 4.81.0
```