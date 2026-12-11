"""
Script para atualizar meta_producao_metros de todas as leituras usando as metas cadastradas
"""
import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from app.models.Tecelagem import LeituraContador, Maquina, MetaPremiacao

def atualizar_metas_leituras():
    """Atualiza meta_producao_metros de todas as leituras usando as metas cadastradas"""
    app = create_app()
    
    with app.app_context():
        print("Iniciando atualização de metas das leituras...")
        print("=" * 60)
        
        # Buscar todas as leituras
        leituras = LeituraContador.query.all()
        total_leituras = len(leituras)
        
        print(f"Total de leituras encontradas: {total_leituras}")
        print()
        
        atualizadas = 0
        com_erro = 0
        sem_meta = 0
        
        for idx, leitura in enumerate(leituras, 1):
            try:
                # Buscar máquina
                maquina = Maquina.query.get(leitura.maquina_id)
                if not maquina:
                    print(f"⚠️  Leitura {leitura.id}: Máquina não encontrada")
                    com_erro += 1
                    continue
                
                # Salvar meta antiga para comparação
                meta_antiga = leitura.meta_producao_metros
                
                # Recalcular meta usando a função do modelo
                leitura.calcular_meta_producao(maquina)
                
                # Verificar se mudou
                if meta_antiga != leitura.meta_producao_metros:
                    print(f"✓ Leitura {leitura.id} (Máquina: {maquina.nome}, Turno: {leitura.turno}, Tipo: {leitura.tipo_tecido})")
                    print(f"  Meta antiga: {meta_antiga} m → Nova meta: {leitura.meta_producao_metros} m")
                    atualizadas += 1
                
                if not leitura.meta_producao_metros:
                    sem_meta += 1
                    print(f"⚠️  Leitura {leitura.id}: Sem meta calculada")
                
                # Commit a cada 50 registros
                if idx % 50 == 0:
                    db.session.commit()
                    print(f"Progresso: {idx}/{total_leituras} leituras processadas...")
                    
            except Exception as e:
                print(f"❌ Erro ao processar leitura {leitura.id}: {e}")
                com_erro += 1
                db.session.rollback()
        
        # Commit final
        try:
            db.session.commit()
            print()
            print("=" * 60)
            print("✅ Atualização concluída!")
            print(f"Total de leituras: {total_leituras}")
            print(f"Leituras atualizadas: {atualizadas}")
            print(f"Leituras sem meta: {sem_meta}")
            print(f"Erros: {com_erro}")
            print("=" * 60)
        except Exception as e:
            print(f"❌ Erro ao fazer commit final: {e}")
            db.session.rollback()

if __name__ == '__main__':
    print("ATUALIZAÇÃO DE METAS DAS LEITURAS")
    print("=" * 60)
    print("Este script irá recalcular a meta_producao_metros de todas")
    print("as leituras usando as metas específicas cadastradas na")
    print("tabela metas_premiacao.")
    print()
    
    resposta = input("Deseja continuar? (s/n): ")
    
    if resposta.lower() == 's':
        atualizar_metas_leituras()
    else:
        print("Operação cancelada.")
