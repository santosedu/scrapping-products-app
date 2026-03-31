Desenvolva um sistema de web scraping para coletar dados de produtos de uma loja online com as seguintes especificações:

1. **Interface Web**: Crie uma interface web interativa para o usuário, contendo dois campos de input:
   - Um para inserir a URL da loja online.
   - Outro para inserir o nome do produto desejado.

2. **Funcionalidade de Web Scraping**: Ao submeter os dados na interface, o sistema deve realizar o web scraping na loja online especificada para coletar informações do produto indicado.

3. **Dados a Serem Coletados**: O sistema deve coletar os seguintes dados:
   - URL da loja online fornecida pelo usuário.
   - Nome do produto pesquisado.
   - Preço atual do produto.
   - Moeda do preço (o sistema deve converter o preço para Reais se necessário).
   - Data e hora da coleta dos dados.

4. **Armazenamento de Dados**: Os dados coletados devem ser salvos em um arquivo `.json` com o seguinte formato estruturado:
   ```json
   {
       "url": "URL da loja online",
       "product_name": "Nome do produto",
       "price": "Preço do produto em Reais",
       "currency": "BRL",
       "date": "Data e hora da coleta no formato ISO 8601"
   }
   ```

5. **Requisitos Adicionais**:
   - O sistema deve lidar com possíveis variações nos layouts das páginas web das lojas online, adaptando a lógica de scraping conforme necessário.
   - Implementar tratamento de erros para situações como URLs inválidas, produtos não encontrados, ou falhas no processo de scraping.
   - Considerar a implementação de delays entre requisições para evitar sobrecarregar o servidor da loja online e respeitar as políticas de scraping.

6. **Considerações de Implementação**:
   - Desenvolva o sistema utilizando uma linguagem de programação adequada para web scraping, como Python, juntamente com bibliotecas relevantes (por exemplo, `BeautifulSoup`, `Scrapy`, `Requests` para o scraping, e `Flask` ou `Django` para a interface web).
   - Utilize bibliotecas como `forex-python` ou APIs de conversão de moeda para converter preços para Reais.
   - Assegure-se de que o sistema esteja em conformidade com as leis e regulamentos aplicáveis, incluindo termos de serviço das lojas online alvo do scraping.

7. **Documentação e Testes**:
   - Documente o código e a lógica de funcionamento do sistema de forma clara.
   - Inclua testes automatizados para garantir a funcionalidade correta do sistema em diferentes cenários.