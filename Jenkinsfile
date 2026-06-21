pipeline {
    agent any

    environment {
        DATE_TAG  = """${sh(script: "date '+%Y%m%d-%H%M%S'", returnStdout: true).trim()}"""
        IMAGE_TAG = "v${BUILD_NUMBER}-${DATE_TAG}"
    }

    stages {

        stage('Show Build Info') {
            steps {
                sh """
                    echo "========================================"
                    echo "Project  : Gogo Network Analyzer"
                    echo "Language : Python"
                    echo "Build    : ${BUILD_NUMBER}"
                    echo "Tag      : ${IMAGE_TAG}"
                    echo "========================================"
                """
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    cd /home/user1/gogo-network-analyzer
                    pip3 install -r requirements.txt
                '''
            }
        }

        stage('Run Tests') {
            steps {
                sh '''
                    cd /home/user1/gogo-network-analyzer
                    python3 -m pytest tests/ -v
                '''
            }
        }

        stage('Run App') {
            steps {
                sh '''
                    cd /home/user1/gogo-network-analyzer
                    python3 src/main.py --cycles 2 --interface ens33
                '''
            }
        }

        stage('Docker Build') {
            steps {
                sh """
                    cd /home/user1/gogo-network-analyzer
                    docker rm -f gogo-analyzer || true
                    docker build -t gogo-analyzer:${IMAGE_TAG} .
                    docker tag gogo-analyzer:${IMAGE_TAG} gogo-analyzer:latest
                    echo "Built: gogo-analyzer:${IMAGE_TAG}"
                """
            }
        }

        stage('Docker Run') {
            steps {
                sh """
                    docker rm -f gogo-run || true
                    docker run --rm --name gogo-run \
                        gogo-analyzer:${IMAGE_TAG} \
                        python src/main.py --cycles 2 --interface eth0
                """
            }
        }

        stage('Docker Stats') {
            steps {
                sh """
                    docker rm -f gogo-stats || true
                    docker run -d --name gogo-stats \
                        gogo-analyzer:${IMAGE_TAG} \
                        python src/main.py --cycles 2 --interface eth0
                    sleep 5
                    echo "=== Container Resource Usage ==="
                    docker stats --no-stream gogo-stats
                    docker rm -f gogo-stats || true
                """
            }
        }

        stage('Show All Images') {
            steps {
                sh '''
                    echo "=== All Gogo Analyzer Versions ==="
                    docker images gogo-analyzer
                '''
            }
        }
    }

    post {
        success {
            echo "BUILD ${BUILD_NUMBER} SUCCESSFUL - gogo-analyzer:${IMAGE_TAG}"
        }
        failure {
            echo "BUILD ${BUILD_NUMBER} FAILED"
        }
    }
}
