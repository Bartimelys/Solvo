pipeline {
    agent any

    environment {
        PYTHONUNBUFFERED = '1'
        BASE_URL = 'http://127.0.0.1:5001'
        POSTGRES_HOST = '127.0.0.1'
        POSTGRES_PORT = '5432'
        POSTGRES_DB = 'orders_db'
        POSTGRES_USER = 'orders_user'
        POSTGRES_PASSWORD = 'orders_password'
    }

    options {
        timestamps()
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Start PostgreSQL') {
            steps {
                sh '''
                    docker rm -f orders-postgres || true
                    docker run -d --name orders-postgres \
                      -e POSTGRES_DB=$POSTGRES_DB \
                      -e POSTGRES_USER=$POSTGRES_USER \
                      -e POSTGRES_PASSWORD=$POSTGRES_PASSWORD \
                      -p $POSTGRES_PORT:5432 \
                      postgres:16
                '''
                sh '''
                    for i in $(seq 1 30); do
                      docker exec orders-postgres pg_isready -U $POSTGRES_USER -d $POSTGRES_DB && exit 0
                      sleep 2
                    done
                    exit 1
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                    playwright install --with-deps chromium
                '''
            }
        }

        stage('Run Tests') {
            steps {
                sh '''
                    . .venv/bin/activate
                    pytest --alluredir=allure-results
                '''
            }
        }

        stage('Build Allure Report') {
            steps {
                allure([
                    includeProperties: false,
                    jdk: '',
                    results: [[path: 'allure-results']]
                ])
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'allure-results/**', allowEmptyArchive: true
            archiveArtifacts artifacts: 'allure-report/**', allowEmptyArchive: true
            sh 'docker rm -f orders-postgres || true'
        }
    }
}
