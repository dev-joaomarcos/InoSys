"""Tudo o que precisa rodar antes de uma versão nova entrar no ar, em um único comando.

É o comando de pré-deploy do Railway. Um comando só, em vez de vários encadeados com `&&`,
porque o Railway não garante que o pré-deploy passe por um shell.

1. migrate        aplica as migrações pendentes
2. clearsessions  apaga do banco as sessões vencidas
3. criar_admin    cria o Administrador inicial, se ainda não existir

Pode rodar em todo deploy: cada etapa só faz o que falta. Se uma etapa falhar, o comando
termina com erro e o Railway não coloca a versão nova no ar.
"""
from django.core.management import call_command
from django.core.management.base import BaseCommand

ETAPAS = [
    ("Migrações", "migrate", {"interactive": False}),
    ("Sessões vencidas", "clearsessions", {}),
    ("Administrador inicial", "criar_admin", {}),
]


class Command(BaseCommand):
    help = "Prepara o banco para uma versão nova: migrate, clearsessions e criar_admin."

    def handle(self, *args, **opcoes):
        for rotulo, comando, argumentos in ETAPAS:
            self.stdout.write(f"preparar_deploy: {rotulo} ({comando})")
            call_command(comando, stdout=self.stdout, stderr=self.stderr, **argumentos)
        self.stdout.write(self.style.SUCCESS("preparar_deploy: concluído."))
