FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir psutil pandas matplotlib
CMD ["bash","-lc","python runner.py --iters 20000 --repeat 5 --out results.csv && python aggregate_and_plot.py"]
