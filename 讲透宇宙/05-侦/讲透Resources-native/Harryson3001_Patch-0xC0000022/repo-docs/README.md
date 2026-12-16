# Patch-0xC0000022

Ferramenta de pesquisa em C++ nativo para estudar o comportamento do SysMain/Superfetch alterando respostas de `NtCreateFile`.

![C++](https://img.shields.io/badge/C++-00599C?style=for-the-badge&logo=cplusplus&logoColor=white)
![Windows](https://img.shields.io/badge/Windows%2010%2F11-0078D4?style=for-the-badge&logo=windows&logoColor=white)
![WinAPI](https://img.shields.io/badge/WinAPI-111827?style=for-the-badge)
![Pesquisa](https://img.shields.io/badge/Pesquisa%20de%20Sistema-8B5CF6?style=for-the-badge)

## Visão Geral

Patch-0xC0000022 localiza o processo do serviço SysMain e aplica um pequeno patch em tempo de execução para forçar `NtCreateFile` a retornar `STATUS_ACCESS_DENIED` (`0xC0000022`). O objetivo é estudar como o comportamento relacionado ao prefetch muda quando tentativas de criação de arquivos são bloqueadas.

## O Que Ele Faz

- Ativa privilégio de debug.
- Encontra o processo do serviço `SysMain`.
- Resolve o endereço remoto de `NtCreateFile`.
- Pede confirmação antes de aplicar o patch.
- Aplica um patch de 6 bytes.
- Força comportamento de `ACCESS_DENIED` na função alvo.

## Requisitos

- Windows 10 ou Windows 11 x64.
- Visual Studio com ferramentas de C++.
- Permissão de administrador.
- Ambiente de teste controlado.

## Como Compilar

Abra a solução no Visual Studio e compile o projeto:

- `Patch_00.slnx`
- `Patch_00.vcxproj`
- `Patch_00.cpp`
- `patch.cpp`
- `patch.h`

## Como Usar

Execute o programa compilado como Administrador.

O programa mostra o endereço resolvido e pede confirmação:

```txt
Voce Deseja Aplicar Um Patch No Endereco 00000000 ? (s/n):
```

Digite `s` para aplicar o patch ou `n` para cancelar.

## Notas de Segurança

- Este é um projeto de pesquisa, não um ajuste para uso diário.
- Teste em uma VM ou máquina de laboratório.
- Não execute em sistemas de produção.
- Reiniciar o Windows restaura o estado original em tempo de execução.

## Próximos Passos

- Adicionar opção de restaurar/remover o patch.
- Melhorar mensagens de status.
- Adicionar logs.
- Adicionar instruções de build com imagens.
- Explicar tecnicamente os bytes do patch.

## Uso Responsável

Este repositório é voltado para estudo educacional de Windows internals. Use apenas em sistemas que você possui ou tem autorização explícita para testar.
